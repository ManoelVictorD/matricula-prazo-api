"""API HTTP do matricula-prazo-api (FastAPI, OpenAPI em /openapi.json).

Entrada de terceiros é tratada como hostil: corpo com teto em fluxo
(inclusive chunked), validação de domínio no núcleo, rate limit por IP,
headers de segurança e erro genérico sem eco da entrada. GET público de
calendário usa cache com ETag (dado público, sem dado pessoal); POST de
webhook exige chave quando configurada e nunca é cacheado. Auditoria:
uma linha JSON por pedido com método, rota, status e duração — sem
query string, sem corpo, sem IP e sem dado pessoal.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
import uuid
from collections import OrderedDict
from datetime import date
from threading import Lock
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response

from . import __version__
from .config import Config
from .core.dados import buscar_uf, etapas, metadados, ufs
from .core.matricula import AVISO, EntradaInvalida, consultar_prazos, metodologia
from .core.webhook import assinar, montar_eventos, serializar, validar_assinatura

AUDITORIA = logging.getLogger("matricula_prazo_api.auditoria")
_ETAPAS = [
    "inscricao",
    "pre-matricula",
    "rematricula",
    "resultado",
    "confirmacao",
    "segunda-chamada",
    "transferencia",
]
_SCHEMA_WEBHOOK = {
    "requestBody": {
        "required": False,
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {
                        "uf": {"type": "string", "example": "MG"},
                        "etapa": {"type": "string", "enum": _ETAPAS},
                        "referencia": {"type": "string", "format": "date"},
                    },
                }
            }
        },
    }
}


class RateLimit:
    """Token bucket por chave: O(1) por pedido, memória limitada e sem
    despejo explorável (auditoria quíntupla 17/12/2026).

    Antes: janela deslizante com ``_podar`` varrendo todos os baldes a
    cada IP novo com a tabela cheia (amplificação de CPU O(n)) e despejo
    LRU que zerava o balde de IP legítimo sob rotação de IPs. Agora:
    cada balde é só (tokens, último instante); balde ativo nunca é
    despejado — com a tabela cheia, chave nova cai num balde coletivo de
    transbordo com o mesmo limite, então rotacionar IP não ganha cota
    nova nem apaga a de quem já estava. Baldes ociosos há mais de 60 s
    são recolhidos de forma amortizada (no máximo 16 por inserção).
    Por processo: deploy com vários workers multiplica o limite —
    rode 1 worker (Dockerfile) ou limite também no proxy reverso.
    """

    _TRANSBORDO = "\x00transbordo"

    def __init__(self, por_minuto: int, max_baldes: int = 10_000) -> None:
        self.limite = max(1, por_minuto)
        self.max_baldes = max(1, max_baldes)
        # chave -> [tokens, ultimo_instante]
        self._baldes: OrderedDict[str, list[float]] = OrderedDict()
        self._lock = Lock()

    def _recolher_ociosos(self, agora: float) -> None:
        """Remove até 16 baldes mais antigos ociosos há >60 s (amortizado)."""
        for _ in range(16):
            if not self._baldes:
                return
            chave, (_, ultimo) = next(iter(self._baldes.items()))
            if agora - ultimo <= 60:
                return
            del self._baldes[chave]

    def permitir(self, chave: str, agora: float | None = None) -> bool:
        instante = time.monotonic() if agora is None else agora
        with self._lock:
            balde = self._baldes.get(chave)
            if balde is None:
                if len(self._baldes) >= self.max_baldes:
                    self._recolher_ociosos(instante)
                if len(self._baldes) >= self.max_baldes:
                    chave = self._TRANSBORDO
                    balde = self._baldes.get(chave)
                if balde is None:
                    balde = [float(self.limite), instante]
                    self._baldes[chave] = balde
            else:
                self._baldes.move_to_end(chave)
            tokens, ultimo = balde
            tokens = min(float(self.limite), tokens + (instante - ultimo) * self.limite / 60)
            balde[1] = instante
            if tokens < 1:
                balde[0] = tokens
                return False
            balde[0] = tokens - 1
            return True


def _referencia(valor: str | None) -> date | None:
    if not valor:
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise HTTPException(
            status_code=422, detail="referencia inválida (use AAAA-MM-DD)"
        ) from None


_ROTAS_CONHECIDAS = frozenset(
    {
        "/",
        "/health",
        "/docs",
        "/openapi.json",
        "/v1/prazos",
        "/v1/ufs",
        "/v1/etapas",
        "/v1/metodologia",
        "/v1/webhook/janelas",
        "/v1/webhook/validar",
    }
)


def _rota_logavel(path: str) -> str:
    """Rota para a auditoria sem dado pessoal: só rotas conhecidas vão
    ao log; /v1/ufs/{uf} vira o molde e qualquer outro caminho (que pode
    carregar texto digitado por terceiro) vira 'outra'."""
    if path in _ROTAS_CONHECIDAS:
        return path
    if path.startswith("/v1/ufs/"):
        return "/v1/ufs/{uf}"
    return "outra"


def create_app(config: Config | None = None) -> FastAPI:
    cfg = config or Config.do_ambiente()
    app = FastAPI(
        title="matricula-prazo-api",
        version=__version__,
        description=(
            "Prazos de matrícula 2027 por UF e etapa: janelas de inscrição, "
            "pré-matrícula, rematrícula, resultado, confirmação e 2ª chamada com "
            "sistema oficial, documentos, fonte e data — UF sem fonte fica "
            "sem-dado-confirmado, nunca com prazo inventado. Webhook de abertura/"
            "fechamento assinado, cache com ETag e auditoria sem dado pessoal."
        ),
        docs_url="/docs" if cfg.docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if cfg.docs else None,
    )
    limite = RateLimit(cfg.rate_limit_por_minuto)
    app.add_middleware(GZipMiddleware, minimum_size=512)
    metricas = {"requisicoes": 0, "erros": 0, "duracao_ms_total": 0.0}

    @app.middleware("http")
    async def protecoes(request: Request, call_next):  # noqa: ANN001 - assinatura do middleware Starlette
        inicio = time.monotonic()
        tamanho = request.headers.get("content-length")
        if tamanho and tamanho.isdigit() and int(tamanho) > cfg.max_body_bytes:
            resposta: Response = JSONResponse({"detail": "corpo grande demais"}, status_code=413)
        else:
            cliente = request.client.host if request.client else "desconhecido"
            # Rate limit cobre tudo que custa trabalho (/, /docs,
            # /openapi.json, /v1/*); só /health fica fora, para o
            # healthcheck do orquestrador não derrubar a instância.
            if request.url.path != "/health" and not limite.permitir(cliente):
                resposta = JSONResponse(
                    {"detail": "muitas consultas; aguarde um minuto"}, status_code=429
                )
            else:
                resposta = await call_next(request)
        resposta.headers["X-Content-Type-Options"] = "nosniff"
        resposta.headers["X-Frame-Options"] = "DENY"
        resposta.headers["Referrer-Policy"] = "no-referrer"
        if "cache-control" not in resposta.headers:
            resposta.headers["Cache-Control"] = "no-store"
        if cfg.docs and request.url.path == "/docs":
            # Swagger UI (só com docs ligados): CSP própria e mínima
            # para o CDN oficial que o FastAPI referencia — sem ela,
            # default-src 'none' quebrava o /docs em silêncio.
            resposta.headers["Content-Security-Policy"] = (
                "default-src 'none'; script-src https://cdn.jsdelivr.net 'unsafe-inline'; "
                "style-src https://cdn.jsdelivr.net 'unsafe-inline'; "
                "img-src https://fastapi.tiangolo.com data:; connect-src 'self'; "
                "base-uri 'none'; frame-ancestors 'none'"
            )
        else:
            resposta.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'"
            )
        AUDITORIA.info(
            json.dumps(
                {
                    "metodo": request.method,
                    "rota": _rota_logavel(request.url.path),
                    "status": resposta.status_code,
                    "duracao_ms": round((time.monotonic() - inicio) * 1000, 2),
                },
                ensure_ascii=False,
            )
        )
        return resposta

    @app.middleware("http")
    async def observabilidade(request: Request, call_next):  # noqa: ANN001
        """Request-id + log JSON sem PII + métricas RED (ESP-05/20)."""
        inicio = time.monotonic()
        recebido = request.headers.get("x-request-id", "")
        request_id = recebido if recebido.isalnum() and len(recebido) <= 64 else uuid.uuid4().hex
        resposta = await call_next(request)
        duracao = (time.monotonic() - inicio) * 1000
        metricas["requisicoes"] += 1
        metricas["duracao_ms_total"] += duracao
        if resposta.status_code >= 400:
            metricas["erros"] += 1
        resposta.headers["X-Request-ID"] = request_id
        logging.getLogger(__name__ + ".observabilidade").info(
            json.dumps(
                {
                    "request_id": request_id,
                    "metodo": request.method,
                    "rota": request.url.path,
                    "status": resposta.status_code,
                    "duracao_ms": round(duracao, 2),
                },
                ensure_ascii=False,
            )
        )
        return resposta

    def exigir_chave(x_api_key: str | None) -> None:
        if cfg.api_key and not hmac.compare_digest(x_api_key or "", cfg.api_key):
            raise HTTPException(status_code=401, detail="chave de API inválida ou ausente")

    @app.exception_handler(RequestValidationError)
    async def validacao_generica(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Sem eco da entrada: o 422 padrão do FastAPI devolve o valor
        # recebido (input) — aqui só o campo e o tipo do erro.
        erros = [
            {"campo": ".".join(str(p) for p in e["loc"]), "tipo": e["type"]} for e in exc.errors()
        ]
        return JSONResponse({"detail": "parâmetros inválidos", "erros": erros}, status_code=422)

    @app.exception_handler(Exception)
    async def erro_generico(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse({"detail": "erro interno; tente de novo"}, status_code=500)

    async def ler_corpo(request: Request) -> bytes:
        partes: list[bytes] = []
        total = 0
        async for pedaco in request.stream():
            total += len(pedaco)
            if total > cfg.max_body_bytes:
                raise HTTPException(status_code=413, detail="corpo grande demais")
            partes.append(pedaco)
        return b"".join(partes)

    async def ler_json(request: Request) -> dict[str, Any]:
        bruto = await ler_corpo(request)
        if not bruto.strip():
            return {}
        try:
            pedido = json.loads(bruto.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPException(status_code=422, detail="JSON inválido") from None
        if not isinstance(pedido, dict):
            raise HTTPException(status_code=422, detail="envie um objeto JSON")
        return pedido

    def responder_cacheavel(request: Request, payload: dict[str, Any]) -> Response:
        """Cache público com ETag forte: If-None-Match igual devolve 304."""
        corpo = serializar(payload)
        etag = '"' + hashlib.sha256(corpo).hexdigest() + '"'
        cabecalhos = {"ETag": etag, "Cache-Control": "public, max-age=300"}
        if request.headers.get("if-none-match") == etag:
            return Response(status_code=304, headers=cabecalhos)
        return Response(content=corpo, media_type="application/json", headers=cabecalhos)

    def consultar(uf: str | None, etapa: str | None, referencia: str | None) -> dict[str, Any]:
        try:
            return consultar_prazos(uf=uf, etapa=etapa, referencia=_referencia(referencia))
        except EntradaInvalida as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> dict[str, float]:
        """Métricas RED agregadas, sem dado pessoal (ESP-20)."""
        total = metricas["requisicoes"]
        return {
            "requisicoes": total,
            "erros": metricas["erros"],
            "duracao_ms_media": round(metricas["duracao_ms_total"] / total, 2) if total else 0.0,
        }

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "versao": __version__}

    @app.get("/")
    def raiz(request: Request) -> Response:
        meta = metadados()
        return responder_cacheavel(
            request,
            {
                "nome": "matricula-prazo-api",
                "descricao": "Prazos de matrícula 2027 por UF e etapa, com fonte e data.",
                "endpoints": [
                    "GET /v1/prazos?uf=MG&etapa=confirmacao",
                    "GET /v1/ufs",
                    "GET /v1/ufs/{uf}",
                    "GET /v1/etapas",
                    "GET /v1/metodologia",
                    "POST /v1/webhook/janelas (eventos assinados de abertura/fechamento)",
                    "POST /v1/webhook/validar (valida X-Matricula-Assinatura)",
                    *(["GET /openapi.json"] if cfg.docs else []),
                    "GET /health",
                ],
                "versao_dados": meta["versao_dados"],
                "natureza": meta["natureza"],
                "aviso": AVISO,
            },
        )

    @app.get("/v1/prazos")
    def prazos(
        request: Request,
        uf: str | None = Query(None, max_length=2),
        etapa: str | None = Query(None, max_length=32),
        referencia: str | None = Query(None, max_length=10),
    ) -> Response:
        return responder_cacheavel(request, consultar(uf, etapa, referencia))

    @app.get("/v1/ufs")
    def listar_ufs(request: Request) -> Response:
        meta = metadados()
        return responder_cacheavel(
            request,
            {
                "ufs": [
                    {
                        "uf": u["uf"],
                        "nome": u["nome"],
                        "status_dado": u["status_dado"],
                        "total_janelas": len(u["janelas"]),
                    }
                    for u in ufs()
                ],
                "versao_dados": meta["versao_dados"],
                "aviso": AVISO,
            },
        )

    @app.get("/v1/ufs/{uf}")
    def uma_uf(request: Request, uf: str) -> Response:
        if buscar_uf(uf) is None:
            raise HTTPException(status_code=404, detail="UF fora das 27 unidades da federação")
        return responder_cacheavel(request, consultar(uf, None, None))

    @app.get("/v1/etapas")
    def listar_etapas(request: Request) -> Response:
        return responder_cacheavel(
            request, {"etapas": etapas(), "versao_dados": metadados()["versao_dados"]}
        )

    @app.get("/v1/metodologia")
    def ver_metodologia(request: Request) -> Response:
        return responder_cacheavel(request, metodologia())

    @app.post("/v1/webhook/janelas", openapi_extra=_SCHEMA_WEBHOOK)
    async def webhook_janelas(
        request: Request, x_api_key: str | None = Header(default=None)
    ) -> dict[str, Any]:
        """Eventos de abertura/fechamento prontos para o integrador agendar.

        Sem persistência e sem chamada a URL de terceiro: devolve cada
        evento com o corpo canônico e, havendo segredo configurado, a
        assinatura HMAC para o cabeçalho X-Matricula-Assinatura.
        """
        exigir_chave(x_api_key)
        pedido = await ler_json(request)
        uf = pedido.get("uf")
        etapa = pedido.get("etapa")
        referencia_bruta = pedido.get("referencia")
        if uf is not None and not isinstance(uf, str):
            raise HTTPException(status_code=422, detail="uf deve ser texto")
        if etapa is not None and not isinstance(etapa, str):
            raise HTTPException(status_code=422, detail="etapa deve ser texto")
        if referencia_bruta is not None and not isinstance(referencia_bruta, str):
            raise HTTPException(status_code=422, detail="referencia deve ser texto AAAA-MM-DD")
        resultado = consultar(uf, etapa, referencia_bruta)
        referencia = _referencia(referencia_bruta) or date.today()
        eventos = []
        agora = int(time.time())
        for evento in montar_eventos(resultado["resultados"], referencia):
            item: dict[str, Any] = {
                "evento": evento,
                "corpo_canonico": serializar(evento).decode("utf-8"),
            }
            if cfg.webhook_secret:
                item["cabecalho_x_matricula_assinatura"] = assinar(
                    evento, cfg.webhook_secret, agora
                )
            eventos.append(item)
        return {
            "eventos": eventos,
            "assinado": bool(cfg.webhook_secret),
            "como_validar": "POST /v1/webhook/validar com {corpo, assinatura} ou HMAC-SHA256 "
            "de '<timestamp>.<corpo>' com o segredo compartilhado, tolerância de 5 minutos",
            "versao_dados": resultado["versao_dados"],
            "aviso": AVISO,
        }

    @app.post("/v1/webhook/validar")
    async def webhook_validar(
        request: Request, x_api_key: str | None = Header(default=None)
    ) -> dict[str, Any]:
        exigir_chave(x_api_key)
        if not cfg.webhook_secret:
            raise HTTPException(
                status_code=503,
                detail="MATRICULA_WEBHOOK_SECRET não configurado neste servidor",
            )
        pedido = await ler_json(request)
        corpo = pedido.get("corpo")
        assinatura = pedido.get("assinatura")
        if not isinstance(corpo, str) or not isinstance(assinatura, str):
            raise HTTPException(
                status_code=422, detail="envie {corpo: texto, assinatura: 't=...,v1=...'}"
            )
        valido = validar_assinatura(
            corpo.encode("utf-8"), assinatura, cfg.webhook_secret, int(time.time())
        )
        return {"valido": valido}

    return app
