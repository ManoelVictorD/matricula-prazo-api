"""Configuração por variável de ambiente (segredo nunca no código)."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _inteiro(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    bruto = os.environ.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = int(bruto)
    except ValueError:
        return padrao
    return max(minimo, min(maximo, valor))


def _docs(ambiente: str) -> bool:
    """MATRICULA_DOCS explícito manda; sem a flag, /docs e OpenAPI nascem
    desligados em produção e ligados fora dela (auditoria 16/12)."""
    bruto = os.environ.get("MATRICULA_DOCS")
    if bruto is not None:
        return bruto.strip().lower() == "true"
    return ambiente != "prod"


@dataclass(frozen=True)
class Config:
    ambiente: str = "dev"
    api_key: str = ""
    webhook_secret: str = ""
    rate_limit_por_minuto: int = 120
    max_body_bytes: int = 65_536
    docs: bool = True

    @classmethod
    def do_ambiente(cls) -> Config:
        ambiente = os.environ.get("MATRICULA_ENV", "dev").strip().lower()
        api_key = os.environ.get("MATRICULA_API_KEY", "").strip()
        if ambiente == "prod" and not api_key:
            raise RuntimeError(
                "MATRICULA_ENV=prod exige MATRICULA_API_KEY "
                "(fail-closed: API pública sem chave não sobe)."
            )
        return cls(
            ambiente=ambiente,
            api_key=api_key,
            webhook_secret=os.environ.get("MATRICULA_WEBHOOK_SECRET", "").strip(),
            rate_limit_por_minuto=_inteiro("MATRICULA_RATE_LIMIT_PER_MINUTE", 120, 1, 10_000),
            max_body_bytes=_inteiro("MATRICULA_MAX_BODY_BYTES", 65_536, 1_024, 1_048_576),
            docs=_docs(ambiente),
        )
