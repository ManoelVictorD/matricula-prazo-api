"""Motor de prazos de matrícula 2027 por UF e etapa.

Não existe calendário nacional: cada UF tem sistema, etapa e janela
próprios, e perder a confirmação presencial perde a vaga. O motor só
calcula status contra a data de referência a partir das janelas com
fonte/data da base embarcada — data que a fonte não confirma fica
``null`` e UF sem fonte fica ``sem-dado-confirmado``. Nada é estimado.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from .dados import buscar_uf, etapas, metadados, ufs

AVISO = (
    "Confira sempre na secretaria estadual de Educação da sua UF e na escola: "
    "o calendário pode mudar por portaria e esta base só traz janelas com fonte "
    "e data registradas. UF marcada sem-dado-confirmado não tem prazo inventado "
    "aqui — procure o canal oficial da secretaria."
)


class EntradaInvalida(ValueError):
    """Entrada fora do domínio (UF/etapa inexistente, referência inválida)."""


def _data(valor: str | None) -> date | None:
    return date.fromisoformat(valor) if valor else None


def status_janela(janela: dict[str, Any], referencia: date) -> dict[str, Any]:
    """Status da janela na data de referência, sem estimar lado ausente."""
    inicio, fim = _data(janela.get("inicio")), _data(janela.get("fim"))
    dias_para_abrir = (inicio - referencia).days if inicio and referencia < inicio else None
    dias_para_fechar = (fim - referencia).days if fim and referencia <= fim else None
    if fim and referencia > fim:
        status, urgencia = "encerrada", "encerrada"
    elif inicio and referencia < inicio:
        status = "aguardando-abertura"
        urgencia = "alta" if dias_para_abrir is not None and dias_para_abrir <= 7 else "normal"
    elif inicio and fim:
        status = "aberta"
        urgencia = (
            "critica"
            if dias_para_fechar is not None and dias_para_fechar <= 2
            else ("alta" if dias_para_fechar is not None and dias_para_fechar <= 7 else "normal")
        )
    elif fim:
        status = "aberta-inicio-nao-confirmado"
        urgencia = (
            "critica"
            if dias_para_fechar is not None and dias_para_fechar <= 2
            else ("alta" if dias_para_fechar is not None and dias_para_fechar <= 7 else "normal")
        )
    else:
        status, urgencia = "aberta-sem-data-final-confirmada", "alta"
    return {
        "status": status,
        "urgencia": urgencia,
        "dias_para_abrir": dias_para_abrir,
        "dias_para_fechar": dias_para_fechar,
    }


def _enriquecer(uf: dict[str, Any], janela: dict[str, Any], referencia: date) -> dict[str, Any]:
    return {"uf": uf["uf"], "uf_nome": uf["nome"], **janela, **status_janela(janela, referencia)}


def _casa_etapa(janela: dict[str, Any], etapa: str | None) -> bool:
    if etapa is None:
        return True
    return etapa == janela["etapa"] or etapa in janela.get("etapas_alias", [])


def consultar_prazos(
    uf: str | None = None,
    etapa: str | None = None,
    referencia: date | None = None,
) -> dict[str, Any]:
    """Janelas filtradas por UF/etapa com status na data de referência."""
    ref = referencia or date.today()
    if not (date(2026, 1, 1) <= ref <= date(2028, 12, 31)):
        raise EntradaInvalida("data de referência fora do intervalo suportado (2026–2028)")
    codigo_uf = uf.strip().upper() if uf else None
    if codigo_uf is not None and buscar_uf(codigo_uf) is None:
        raise EntradaInvalida("UF inválida: use a sigla de uma das 27 UFs (ex.: MG)")
    codigo_etapa = etapa.strip().lower() if etapa else None
    slugs = {e["slug"] for e in etapas()}
    if codigo_etapa is not None and codigo_etapa not in slugs:
        raise EntradaInvalida(f"etapa inválida: use uma de {sorted(slugs)}")
    resultados: list[dict[str, Any]] = []
    for item in ufs():
        if codigo_uf and item["uf"] != codigo_uf:
            continue
        janelas = [
            _enriquecer(item, j, ref) for j in item["janelas"] if _casa_etapa(j, codigo_etapa)
        ]
        if codigo_etapa and item["status_dado"] == "confirmado" and not janelas:
            continue
        if codigo_etapa and not codigo_uf and item["status_dado"] != "confirmado":
            continue
        resultados.append(
            {
                "uf": item["uf"],
                "nome": item["nome"],
                "status_dado": item["status_dado"],
                "nota": item.get("nota"),
                "janelas": janelas,
            }
        )
    meta = metadados()
    return {
        "filtros": {"uf": codigo_uf, "etapa": codigo_etapa, "referencia": ref.isoformat()},
        "ano_letivo": meta["ano_letivo"],
        "total_ufs": len(resultados),
        "total_janelas": sum(len(r["janelas"]) for r in resultados),
        "resultados": resultados,
        "versao_dados": meta["versao_dados"],
        "atualizado_em": meta["atualizado_em"],
        "aviso": AVISO,
    }


def metodologia() -> dict[str, Any]:
    meta = metadados()
    return {
        "metodologia": meta["metodologia_resumo"],
        "natureza": meta["natureza"],
        "fonte_dor": meta["fonte_dor"],
        "ufs_com_dado_confirmado": meta["ufs_com_dado_confirmado"],
        "total_ufs": meta["total_ufs"],
        "total_janelas": meta["total_janelas"],
        "versao_dados": meta["versao_dados"],
        "atualizado_em": meta["atualizado_em"],
        "aviso": AVISO,
    }
