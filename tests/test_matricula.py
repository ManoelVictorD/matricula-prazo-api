"""Motor: status por janela, filtros, honestidade do dado e webhook."""

from datetime import date

import pytest

from matricula_prazo_api.core.dados import etapas, metadados, ufs
from matricula_prazo_api.core.matricula import EntradaInvalida, consultar_prazos, status_janela
from matricula_prazo_api.core.webhook import montar_eventos

REF = date(2026, 12, 17)


def test_base_cobre_27_ufs_6_confirmadas():
    meta = metadados()
    assert meta["total_ufs"] == 27
    assert sorted(meta["ufs_com_dado_confirmado"]) == ["AL", "MG", "MS", "PA", "RJ", "RS"]
    assert meta["total_janelas"] == 9


def test_toda_janela_tem_fonte_data_e_documentos():
    for uf in ufs():
        for janela in uf["janelas"]:
            assert "https://" in janela["fonte"] and janela["data_fonte"]
            assert janela["sistema_oficial"] and janela["documentos"]
            assert janela["inicio"] or janela["fim"]


def test_uf_sem_dado_nao_inventa_prazo():
    resultado = consultar_prazos(uf="SP", referencia=REF)
    (sp,) = resultado["resultados"]
    assert sp["status_dado"] == "sem-dado-confirmado"
    assert sp["janelas"] == [] and "Não inventamos prazo" in sp["nota"]


def test_mg_sucem_resultado_e_confirmacao():
    resultado = consultar_prazos(uf="MG", referencia=REF)
    janelas = {j["etapa"]: j for j in resultado["resultados"][0]["janelas"]}
    assert janelas["resultado"]["inicio"] == "2026-12-15"
    assert janelas["resultado"]["status"] == "encerrada"
    assert "Sucem" in janelas["confirmacao"]["sistema_oficial"]
    assert janelas["confirmacao"]["inicio"] == "2026-12-28"
    assert janelas["confirmacao"]["fim"] == "2027-01-15"
    assert janelas["confirmacao"]["status"] == "aguardando-abertura"
    assert janelas["confirmacao"]["dias_para_abrir"] == 11


def test_janelas_citadas_na_analise():
    esperado = {
        ("RJ", "resultado"): ("2026-12-17", None),
        ("RS", "confirmacao"): ("2026-12-09", "2026-12-18"),
        ("RS", "segunda-chamada"): ("2026-12-13", "2027-01-06"),
        ("PA", "rematricula"): ("2026-12-16", "2026-12-23"),
        ("PA", "inscricao"): ("2027-01-11", "2027-01-24"),
        ("AL", "pre-matricula"): ("2026-12-12", "2026-12-30"),
        ("MS", "pre-matricula"): ("2026-11-09", "2027-01-06"),
    }
    for (uf, etapa), (inicio, fim) in esperado.items():
        resultado = consultar_prazos(uf=uf, etapa=etapa, referencia=REF)
        (janela,) = resultado["resultados"][0]["janelas"]
        assert (janela["inicio"], janela["fim"]) == (inicio, fim), (uf, etapa)


def test_transferencia_casa_alias_rs():
    resultado = consultar_prazos(uf="RS", etapa="transferencia", referencia=REF)
    assert resultado["total_janelas"] == 1
    assert resultado["resultados"][0]["janelas"][0]["etapa"] == "segunda-chamada"


def test_status_nos_limites():
    janela = {"inicio": "2026-12-28", "fim": "2027-01-15"}
    assert status_janela(janela, date(2026, 12, 27))["status"] == "aguardando-abertura"
    assert status_janela(janela, date(2026, 12, 28))["status"] == "aberta"
    assert status_janela(janela, date(2027, 1, 15))["dias_para_fechar"] == 0
    assert status_janela(janela, date(2027, 1, 15))["urgencia"] == "critica"
    assert status_janela(janela, date(2027, 1, 16))["status"] == "encerrada"


def test_urgencia_por_dias_para_fechar():
    janela = {"inicio": "2026-12-12", "fim": "2026-12-30"}
    assert status_janela(janela, date(2026, 12, 28))["urgencia"] == "critica"
    assert status_janela(janela, date(2026, 12, 24))["urgencia"] == "alta"
    assert status_janela(janela, date(2026, 12, 20))["urgencia"] == "normal"


def test_status_lado_ausente_honesto():
    so_fim = {"inicio": None, "fim": "2027-01-06"}
    assert status_janela(so_fim, REF)["status"] == "aberta-inicio-nao-confirmado"
    so_inicio = {"inicio": "2026-12-17", "fim": None}
    assert status_janela(so_inicio, REF)["status"] == "aberta-sem-data-final-confirmada"
    assert status_janela(so_inicio, date(2026, 12, 16))["status"] == "aguardando-abertura"


def test_filtro_etapa_sem_uf_so_confirmadas():
    resultado = consultar_prazos(etapa="confirmacao", referencia=REF)
    assert {r["uf"] for r in resultado["resultados"]} == {"MG", "RS"}


def test_sem_filtro_traz_todas():
    resultado = consultar_prazos(referencia=REF)
    assert resultado["total_ufs"] == 27 and resultado["total_janelas"] == 9
    assert "secretaria estadual" in resultado["aviso"]


@pytest.mark.parametrize("uf,etapa", [("XX", None), ("M", None), (None, "formatura"), ("MG", "x")])
def test_entrada_invalida_recusada(uf, etapa):
    with pytest.raises(EntradaInvalida):
        consultar_prazos(uf=uf, etapa=etapa, referencia=REF)


def test_referencia_fora_do_intervalo():
    with pytest.raises(EntradaInvalida):
        consultar_prazos(referencia=date(2030, 1, 1))


def test_etapas_completas():
    assert [e["slug"] for e in etapas()] == [
        "inscricao",
        "pre-matricula",
        "rematricula",
        "resultado",
        "confirmacao",
        "segunda-chamada",
        "transferencia",
    ]


def test_webhook_eventos_abre_e_fecha():
    resultado = consultar_prazos(uf="MG", etapa="confirmacao", referencia=REF)
    eventos = montar_eventos(resultado["resultados"], REF)
    nomes = {(e["evento"], e["disparar_em"]) for e in eventos}
    assert ("matricula.janela.abre", "2026-12-21") in nomes
    assert ("matricula.janela.abre", "2026-12-28") in nomes
    assert ("matricula.janela.ultimo_dia", "2027-01-15") in nomes
    assert all(e["fonte"] and e["data_fonte"] for e in eventos)
    assert len({e["idempotencia"] for e in eventos}) == len(eventos)
    assert eventos == sorted(eventos, key=lambda e: e["disparar_em"])


def test_webhook_sem_evento_passado():
    resultado = consultar_prazos(uf="AL", referencia=date(2027, 2, 1))
    assert montar_eventos(resultado["resultados"], date(2027, 2, 1)) == []


def test_validacao_da_base_recusa_janela_ruim(tmp_path, monkeypatch):
    import json as _json

    from matricula_prazo_api.core import dados as dados_mod

    base = _json.loads(
        (
            dados_mod.Path(__file__).resolve().parent.parent / "data" / "prazos-matricula.json"
        ).read_text(encoding="utf-8")
    )

    def tenta(mutacao):
        copia = _json.loads(_json.dumps(base))
        mutacao(copia)
        caminho = tmp_path / "dados.json"
        caminho.write_text(_json.dumps(copia), encoding="utf-8")
        monkeypatch.setenv("MATRICULA_DADOS", str(caminho))
        dados_mod._CACHE = None
        try:
            with pytest.raises((ValueError, KeyError)):
                dados_mod.carregar_dados()
        finally:
            dados_mod._CACHE = None
            monkeypatch.delenv("MATRICULA_DADOS", raising=False)

    tenta(lambda d: d["ufs"].pop())  # 26 UFs
    tenta(lambda d: d["ufs"][0].update(status_dado="chute"))

    def janela_al(d):
        return next(u for u in d["ufs"] if u["uf"] == "AL")["janelas"][0]

    def sp_com_janela(d):
        next(u for u in d["ufs"] if u["uf"] == "SP")["janelas"].append(dict(janela_al(d)))

    tenta(sp_com_janela)  # sem-dado-confirmado com janela
    tenta(lambda d: janela_al(d).update(fonte=""))
    tenta(lambda d: janela_al(d).update(inicio="2027-02-01", fim="2027-01-01"))
    tenta(lambda d: janela_al(d).update(inicio=None, fim=None))
    tenta(lambda d: janela_al(d).update(documentos=[]))
    dados_mod._CACHE = None
