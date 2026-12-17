"""Dados embarcados, versionados e editáveis (``data/prazos-matricula.json``).

Calendários de matrícula 2027 por UF/etapa com fonte e data por janela.
UF sem janela confirmada fica ``sem-dado-confirmado`` — prazo nunca é
inventado. Editar o JSON atualiza a base sem tocar no código; a versão
dos dados vai em toda resposta.
"""

from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

_CACHE: dict[str, Any] | None = None


def _caminho_dados() -> Path:
    explicito = os.environ.get("MATRICULA_DADOS", "").strip()
    if explicito:
        return Path(explicito)
    return Path(__file__).resolve().parents[3] / "data" / "prazos-matricula.json"


def _validar_janela(uf: str, janela: Any, etapas_conhecidas: frozenset[str] = frozenset()) -> None:
    if not isinstance(janela, dict):
        raise ValueError(f"janela {uf} não é um objeto: {type(janela).__name__}")
    for campo in ("etapa", "rotulo", "sistema_oficial", "fonte", "data_fonte"):
        if not isinstance(janela.get(campo), str) or not janela[campo].strip():
            raise ValueError(f"janela {uf}/{janela.get('etapa')} sem {campo}")
    if etapas_conhecidas and janela["etapa"] not in etapas_conhecidas:
        raise ValueError(f"janela {uf} com etapa desconhecida: {janela['etapa']!r}")
    # Proveniência rastreável (AUD-08): fonte sem URL oficial não é
    # auditável — rótulo genérico não entra na base.
    urls = [tok.strip("()[]<>\"',;") for tok in janela["fonte"].split() if "://" in tok]
    if not any(
        (u := urlparse(tok)).scheme == "https" and bool(u.hostname) and "." in u.hostname
        for tok in urls
    ):
        raise ValueError(f"janela {uf}/{janela['etapa']} sem URL https na fonte")
    if not isinstance(janela.get("documentos"), list) or not janela["documentos"]:
        raise ValueError(f"janela {uf}/{janela.get('etapa')} sem documentos")
    inicio, fim = janela.get("inicio"), janela.get("fim")
    if inicio is None and fim is None:
        raise ValueError(f"janela {uf}/{janela.get('etapa')} sem início nem fim")
    for valor in (inicio, fim, janela["data_fonte"]):
        if valor is not None:
            date.fromisoformat(str(valor))
    if inicio and fim and inicio > fim:
        raise ValueError(f"janela {uf}/{janela.get('etapa')} com início depois do fim")


def carregar_dados() -> dict[str, Any]:
    """Lê e valida o arquivo de dados (cache em memória)."""
    global _CACHE
    if _CACHE is None:
        bruto = json.loads(_caminho_dados().read_text(encoding="utf-8"))
        if not isinstance(bruto, dict) or not isinstance(bruto.get("ufs"), list):
            raise ValueError("data/prazos-matricula.json inválido: falta a lista 'ufs'")
        if len(bruto["ufs"]) != 27:
            raise ValueError("base deve cobrir as 27 UFs (com dado ou sem-dado-confirmado)")
        if not isinstance(bruto.get("etapas"), list) or not bruto["etapas"]:
            raise ValueError("data/prazos-matricula.json inválido: falta a lista 'etapas'")
        etapas_conhecidas = frozenset(
            str(e.get("slug", "")) for e in bruto["etapas"] if isinstance(e, dict)
        )
        vistos: set[str] = set()
        for item in bruto["ufs"]:
            if not isinstance(item, dict):
                raise ValueError("item de 'ufs' não é um objeto")
            uf = str(item.get("uf", ""))
            if len(uf) != 2 or uf in vistos or not item.get("nome"):
                raise ValueError(f"UF inválida ou duplicada: {uf!r}")
            vistos.add(uf)
            if item.get("status_dado") not in ("confirmado", "sem-dado-confirmado"):
                raise ValueError(f"UF {uf} com status_dado inválido")
            if item["status_dado"] == "sem-dado-confirmado" and item.get("janelas"):
                raise ValueError(f"UF {uf} sem dado confirmado não pode ter janela")
            if not isinstance(item.get("janelas"), list):
                raise ValueError(f"UF {uf} sem lista 'janelas'")
            for janela in item["janelas"]:
                _validar_janela(uf, janela, etapas_conhecidas)
        _CACHE = bruto
    return _CACHE


def ufs() -> list[dict[str, Any]]:
    return list(carregar_dados()["ufs"])


def buscar_uf(uf: str) -> dict[str, Any] | None:
    codigo = (uf or "").strip().upper()
    for item in ufs():
        if item["uf"] == codigo:
            return item
    return None


def etapas() -> list[dict[str, Any]]:
    return list(carregar_dados()["etapas"])


def metadados() -> dict[str, Any]:
    dados = carregar_dados()
    confirmadas = [u for u in ufs() if u["status_dado"] == "confirmado"]
    return {
        "versao_dados": dados.get("versao_dados"),
        "atualizado_em": dados.get("atualizado_em"),
        "ano_letivo": dados.get("ano_letivo"),
        "natureza": dados.get("natureza"),
        "fonte_dor": dados.get("fonte_dor"),
        "metodologia_resumo": dados.get("metodologia_resumo"),
        "total_ufs": len(ufs()),
        "ufs_com_dado_confirmado": [u["uf"] for u in confirmadas],
        "total_janelas": sum(len(u["janelas"]) for u in confirmadas),
    }
