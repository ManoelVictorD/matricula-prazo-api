"""API HTTP: endpoints, cache ETag, chave, rate limit, headers e webhook."""

import logging

from fastapi.testclient import TestClient

from matricula_prazo_api.app import RateLimit, create_app
from matricula_prazo_api.config import Config


def cliente(**kwargs):
    return TestClient(create_app(Config(**kwargs)))


def test_health_e_raiz():
    c = cliente()
    assert c.get("/health").json()["status"] == "ok"
    raiz = c.get("/").json()
    assert raiz["nome"] == "matricula-prazo-api"
    assert any("/v1/prazos?uf=MG" in e for e in raiz["endpoints"])


def test_prazos_filtro_e_status():
    c = cliente()
    r = c.get("/v1/prazos", params={"uf": "MG", "etapa": "confirmacao", "referencia": "2026-12-17"})
    assert r.status_code == 200
    corpo = r.json()
    janela = corpo["resultados"][0]["janelas"][0]
    assert janela["inicio"] == "2026-12-28" and janela["status"] == "aguardando-abertura"
    assert corpo["versao_dados"] and "secretaria" in corpo["aviso"]


def test_prazos_sem_filtro_e_uf_sem_dado():
    c = cliente()
    assert c.get("/v1/prazos", params={"referencia": "2026-12-17"}).json()["total_ufs"] == 27
    sp = c.get("/v1/ufs/SP").json()["resultados"][0]
    assert sp["status_dado"] == "sem-dado-confirmado" and sp["janelas"] == []


def test_ufs_etapas_metodologia_openapi():
    c = cliente()
    assert len(c.get("/v1/ufs").json()["ufs"]) == 27
    assert len(c.get("/v1/etapas").json()["etapas"]) == 7
    assert c.get("/v1/metodologia").json()["total_janelas"] == 9
    spec = c.get("/openapi.json").json()
    assert "/v1/prazos" in spec["paths"] and "/v1/webhook/janelas" in spec["paths"]


def test_uf_inexistente_404_e_invalida_422():
    c = cliente()
    assert c.get("/v1/ufs/XX").status_code == 404
    assert c.get("/v1/prazos", params={"uf": "XX"}).status_code == 422
    assert c.get("/v1/prazos", params={"etapa": "formatura"}).status_code == 422
    assert c.get("/v1/prazos", params={"referencia": "17/12/2026"}).status_code == 422


def test_cache_etag_304():
    c = cliente()
    r = c.get("/v1/prazos", params={"uf": "MG", "referencia": "2026-12-17"})
    assert r.headers["cache-control"] == "public, max-age=300"
    etag = r.headers["etag"]
    r2 = c.get(
        "/v1/prazos",
        params={"uf": "MG", "referencia": "2026-12-17"},
        headers={"if-none-match": etag},
    )
    assert r2.status_code == 304 and r2.content == b""


def test_headers_de_seguranca():
    r = cliente().get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]


def test_webhook_assinado_e_validacao():
    c = cliente(api_key="chave-" + "teste", webhook_secret="segredo-" + "teste")
    assert c.post("/v1/webhook/janelas", json={"uf": "MG"}).status_code == 401
    r = c.post(
        "/v1/webhook/janelas",
        json={"uf": "MG", "etapa": "confirmacao", "referencia": "2026-12-17"},
        headers={"x-api-key": "chave-teste"},
    )
    assert r.status_code == 200 and r.json()["assinado"] is True
    evento = r.json()["eventos"][0]
    v = c.post(
        "/v1/webhook/validar",
        json={
            "corpo": evento["corpo_canonico"],
            "assinatura": evento["cabecalho_x_matricula_assinatura"],
        },
        headers={"x-api-key": "chave-teste"},
    )
    assert v.json()["valido"] is True


def test_webhook_sem_segredo_503_na_validacao():
    c = cliente()
    r = c.post("/v1/webhook/validar", json={"corpo": "{}", "assinatura": "t=1,v1=x"})
    assert r.status_code == 503
    r2 = c.post("/v1/webhook/janelas", json={"uf": "PA", "referencia": "2026-12-17"})
    assert r2.status_code == 200 and r2.json()["assinado"] is False


def test_webhook_tipos_errados_422():
    c = cliente()
    for corpo in ({"uf": 123}, {"etapa": ["x"]}, {"referencia": 20261217}, ["lista"]):
        assert c.post("/v1/webhook/janelas", json=corpo).status_code == 422


def test_rate_limit_429():
    c = cliente(rate_limit_por_minuto=3)
    codigos = [c.get("/v1/ufs").status_code for _ in range(5)]
    assert codigos[:3] == [200, 200, 200] and 429 in codigos[3:]


def test_rate_limit_memoria_limitada():
    limite = RateLimit(por_minuto=100, max_baldes=5)
    for i in range(50):
        assert limite.permitir(f"ip-{i}")
    assert len(limite._baldes) <= 6  # teto + balde coletivo de transbordo


def test_corpo_grande_413():
    c = cliente(max_body_bytes=1024)
    r = c.post("/v1/webhook/janelas", content=b"x" * 2048)
    assert r.status_code == 413


def test_auditoria_sem_dado_pessoal(caplog):
    c = cliente()
    with caplog.at_level(logging.INFO, logger="matricula_prazo_api.auditoria"):
        c.get("/v1/prazos", params={"uf": "MG", "referencia": "2026-12-17"})
    linhas = [r.message for r in caplog.records]
    assert linhas and '"rota": "/v1/prazos"' in linhas[-1]
    assert "MG" not in linhas[-1] and "2026-12-17" not in linhas[-1]


def test_docs_desligados():
    c = cliente(docs=False)
    assert c.get("/openapi.json").status_code == 404


def test_config_do_ambiente(monkeypatch):
    monkeypatch.setenv("MATRICULA_ENV", "prod")
    monkeypatch.delenv("MATRICULA_API_KEY", raising=False)
    try:
        Config.do_ambiente()
        raise AssertionError("prod sem chave deveria falhar (fail-closed)")
    except RuntimeError:
        # Esperado: producao sem chave nao sobe (fail-closed sob teste).
        pass
    monkeypatch.setenv("MATRICULA_API_KEY", "chave")
    monkeypatch.setenv("MATRICULA_RATE_LIMIT_PER_MINUTE", "abc")
    monkeypatch.setenv("MATRICULA_MAX_BODY_BYTES", "999999999")
    cfg = Config.do_ambiente()
    assert cfg.rate_limit_por_minuto == 120  # inválido volta ao padrão
    assert cfg.max_body_bytes == 1_048_576  # teto aplicado
    assert cfg.docs is False  # prod sem flag: docs desligados
    monkeypatch.setenv("MATRICULA_DOCS", "true")
    assert Config.do_ambiente().docs is True
    monkeypatch.setenv("MATRICULA_ENV", "dev")
    monkeypatch.delenv("MATRICULA_DOCS")
    assert Config.do_ambiente().docs is True
