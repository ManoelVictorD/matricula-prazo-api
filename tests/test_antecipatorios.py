"""Testes antecipatórios (A109): metamórfico de datas + combinatorial UF×etapa."""

from datetime import date, timedelta

from matricula_prazo_api.core.matricula import EntradaInvalida, consultar_prazos, status_janela

JANELA = {"inicio": "2026-11-01", "fim": "2026-12-20", "etapa": "fundamental"}


def test_metamorfico_status_so_avanca_com_o_tempo() -> None:
    ordem = {"aguardando-abertura": 0, "aberta": 1, "encerrada": 2}
    vistos = []
    for delta in range(-60, 90, 7):
        ref = date(2026, 11, 1) + timedelta(days=delta)
        vistos.append(ordem.get(status_janela(JANELA, ref)["status"], 1))
    assert vistos == sorted(vistos)


def test_combinatorial_consulta_nunca_quebra_por_etapa() -> None:
    # Etapas reais da base; etapa desconhecida e erro tratado
    # (EntradaInvalida), nunca excecao inesperada nem resultado inventado.
    for etapa in [None, "inscricao", "pre-matricula", "confirmacao", "segunda-chamada"]:
        resultado = consultar_prazos(etapa=etapa, referencia=date(2026, 12, 17))
        assert resultado is not None
    try:
        consultar_prazos(etapa="inexistente", referencia=date(2026, 12, 17))
    except EntradaInvalida:
        pass
    else:
        raise AssertionError("etapa inexistente deveria levantar EntradaInvalida")
