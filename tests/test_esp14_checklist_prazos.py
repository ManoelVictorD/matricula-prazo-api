"""ESP-14, teste baseado em lista de verificação (ISTQB CTFL v4.0,
seção 4.4.3), passada de 2026-12-28.

Regra central: a consulta de prazos de matrícula por estado e etapa
só devolve janela confirmada com fonte, e estado sem dado não ganha
prazo inventado. Cobertura declarada: a lista cobre 7 de 7 itens da
regra, sendo base com 27 estados, toda janela com fonte e sistema
oficial, estado sem dado com janela vazia e aviso, Minas Gerais com
resultado e confirmação, filtro por etapa, apelido de transferência
e status nos limites da janela. Cada item é um teste executado.
"""

from datetime import date

from matricula_prazo_api.core.dados import metadados, ufs
from matricula_prazo_api.core.matricula import consultar_prazos, status_janela

REF = date(2026, 12, 17)


def _base_cobre_os_27_estados():
    meta = metadados()
    assert meta["total_ufs"] == 27
    assert sorted(meta["ufs_com_dado_confirmado"]) == ["AL", "MG", "MS", "PA", "RJ", "RS"]


def _toda_janela_tem_fonte_e_sistema_oficial():
    for uf in ufs():
        for janela in uf["janelas"]:
            assert "https://" in janela["fonte"]
            assert janela["data_fonte"] and janela["sistema_oficial"]
            assert janela["inicio"] or janela["fim"]


def _estado_sem_dado_nao_inventa_prazo():
    resultado = consultar_prazos(uf="SP", referencia=REF)
    (sp,) = resultado["resultados"]
    assert sp["status_dado"] == "sem-dado-confirmado"
    assert sp["janelas"] == []
    assert "Não inventamos prazo" in sp["nota"]


def _minas_gerais_resultado_e_confirmacao():
    resultado = consultar_prazos(uf="MG", referencia=REF)
    janelas = {j["etapa"]: j for j in resultado["resultados"][0]["janelas"]}
    assert janelas["resultado"]["status"] == "encerrada"
    assert janelas["confirmacao"]["inicio"] == "2026-12-28"
    assert janelas["confirmacao"]["status"] == "aguardando-abertura"
    assert janelas["confirmacao"]["dias_para_abrir"] == 11


def _filtro_por_etapa_isola_a_janela():
    resultado = consultar_prazos(uf="MG", etapa="confirmacao", referencia=REF)
    assert resultado["total_janelas"] == 1
    assert resultado["resultados"][0]["janelas"][0]["etapa"] == "confirmacao"


def _apelido_transferencia_casa_segunda_chamada():
    resultado = consultar_prazos(uf="RS", etapa="transferencia", referencia=REF)
    assert resultado["total_janelas"] == 1
    assert resultado["resultados"][0]["janelas"][0]["etapa"] == "segunda-chamada"


def _status_nos_limites_da_janela():
    janela = {"inicio": "2027-01-10", "fim": "2027-01-20"}
    assert status_janela(janela, date(2027, 1, 9))["status"] == "aguardando-abertura"
    assert status_janela(janela, date(2027, 1, 10))["status"] == "aberta"
    assert status_janela(janela, date(2027, 1, 20))["status"] == "aberta"
    assert status_janela(janela, date(2027, 1, 21))["status"] == "encerrada"


LISTA = [
    ("a base cobre os 27 estados com 6 confirmados", _base_cobre_os_27_estados),
    ("toda janela tem fonte, data e sistema oficial", _toda_janela_tem_fonte_e_sistema_oficial),
    ("estado sem dado devolve vazio com aviso, sem inventar", _estado_sem_dado_nao_inventa_prazo),
    ("Minas Gerais separa resultado de confirmação", _minas_gerais_resultado_e_confirmacao),
    ("filtro por etapa isola exatamente a janela pedida", _filtro_por_etapa_isola_a_janela),
    ("apelido transferência casa a segunda chamada", _apelido_transferencia_casa_segunda_chamada),
    ("status muda nos dias exatos de abertura e fechamento", _status_nos_limites_da_janela),
]


def test_lista_de_verificacao_dos_prazos_completa():
    assert len(LISTA) == 7
    for nome, verificar in LISTA:
        verificar()
        assert nome
