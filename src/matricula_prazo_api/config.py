"""Configuração por variável de ambiente (segredo nunca no código).

Fail-closed de ambiente (auditoria quíntupla 17/12/2026): só ambientes
conhecidos sobem. Qualquer apelido de produção (``production``,
``producao``, ``prd``...) exige chave e nasce sem /docs — antes, só o
literal ``prod`` era reconhecido e ``MATRICULA_ENV=production`` subia
sem chave e com docs ligados. Ambiente desconhecido é erro de
configuração e a API não sobe, em vez de cair no modo dev permissivo.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# Apelidos aceitos por classe de ambiente. Fora desta lista, não sobe.
AMBIENTES_PRODUCAO = frozenset({"prod", "production", "producao", "produção", "prd"})
AMBIENTES_DESENVOLVIMENTO = frozenset(
    {"dev", "development", "desenvolvimento", "local", "test", "testing", "teste"}
)
AMBIENTES_HOMOLOGACAO = frozenset(
    {"staging", "stage", "homolog", "homologacao", "homologação", "hml", "qa"}
)
AMBIENTES_CONHECIDOS = AMBIENTES_PRODUCAO | AMBIENTES_DESENVOLVIMENTO | AMBIENTES_HOMOLOGACAO


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


def _validar_ambiente(ambiente: str) -> str:
    normalizado = (ambiente or "").strip().lower()
    if normalizado not in AMBIENTES_CONHECIDOS:
        raise RuntimeError(
            f"MATRICULA_ENV={ambiente!r} não é um ambiente conhecido "
            f"({', '.join(sorted(AMBIENTES_CONHECIDOS))}); "
            "fail-closed: a API não sobe com ambiente não reconhecido."
        )
    return normalizado


def _docs(ambiente: str) -> bool:
    """MATRICULA_DOCS explícito manda; sem a flag, /docs e OpenAPI só
    nascem ligados em desenvolvimento — produção e homologação nascem
    sem docs (auditoria 16/12, reforçado em 17/12 para todo apelido)."""
    bruto = os.environ.get("MATRICULA_DOCS")
    if bruto is not None:
        return bruto.strip().lower() == "true"
    return ambiente in AMBIENTES_DESENVOLVIMENTO


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str = ""
    webhook_secret: str = ""
    rate_limit_por_minuto: int = 120
    max_body_bytes: int = 65_536
    docs: bool = True

    def __post_init__(self) -> None:
        # A trava vale também para construção direta (testes, embed),
        # não só para Config.do_ambiente().
        ambiente = _validar_ambiente(self.ambiente)
        object.__setattr__(self, "ambiente", ambiente)
        if ambiente in AMBIENTES_PRODUCAO and not self.api_key:
            raise RuntimeError(
                f"MATRICULA_ENV={ambiente} exige MATRICULA_API_KEY "
                "(fail-closed: API pública sem chave não sobe)."
            )

    @property
    def producao(self) -> bool:
        return self.ambiente in AMBIENTES_PRODUCAO

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = _validar_ambiente(os.environ.get("MATRICULA_ENV", "dev"))
        return cls(
            ambiente=ambiente,
            api_key=os.environ.get("MATRICULA_API_KEY", "").strip(),
            webhook_secret=os.environ.get("MATRICULA_WEBHOOK_SECRET", "").strip(),
            rate_limit_por_minuto=_inteiro("MATRICULA_RATE_LIMIT_PER_MINUTE", 120, 1, 10_000),
            max_body_bytes=_inteiro("MATRICULA_MAX_BODY_BYTES", 65_536, 1_024, 1_048_576),
            docs=_docs(ambiente),
        )
