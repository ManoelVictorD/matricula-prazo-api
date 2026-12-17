"""Entrada hostil: nada quebra, nada vaza, tetos valem, assinatura resiste."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from matricula_prazo_api.app import create_app
from matricula_prazo_api.config import Config
from matricula_prazo_api.core.matricula import EntradaInvalida, consultar_prazos
from matricula_prazo_api.core.webhook import assinar, serializar, validar_assinatura

# URI placeholder montada em pedaços (baseline v2.21: userinfo literal
# em teste tripa o TruffleHog verified,unknown).
PLACEHOLDER = "https://" + "usuario" + ":" + "senha" + "@" + "exemplo.invalid/x"


def test_placeholder_montado_em_pedacos():
    assert PLACEHOLDER.startswith("https://")
    cliente = TestClient(create_app(Config()))
    r = cliente.get("/v1/prazos", params={"uf": PLACEHOLDER})
    assert r.status_code in (422,)
    assert "senha" not in r.text


@pytest.mark.parametrize("uf", ["x" * 5000, "MG\x00", "../MG", "MG;DROP", "🇧🇷", ""])
def test_uf_hostil_recusada(uf):
    if uf == "":
        assert consultar_prazos(uf=uf, referencia=date(2026, 12, 17))["total_ufs"] == 27
    else:
        with pytest.raises(EntradaInvalida):
            consultar_prazos(uf=uf, referencia=date(2026, 12, 17))


def test_erro_nao_ecoa_entrada():
    cliente = TestClient(create_app(Config()))
    r = cliente.get("/v1/prazos", params={"etapa": "SEGREDO-DO-USUARIO"})
    assert r.status_code == 422 and "SEGREDO-DO-USUARIO" not in r.text


def test_json_quebrado_422():
    cliente = TestClient(create_app(Config()))
    r = cliente.post(
        "/v1/webhook/janelas", content=b"{quebrado", headers={"content-type": "application/json"}
    )
    assert r.status_code == 422


def test_assinatura_replay_e_adulteracao():
    payload = {"evento": "matricula.janela.ultimo_dia"}
    cabecalho = assinar(payload, "segredo", 1_700_000_000)
    corpo = serializar(payload)
    assert validar_assinatura(corpo, cabecalho, "segredo", 1_700_000_100)
    assert not validar_assinatura(corpo, cabecalho, "segredo", 1_700_001_000)
    assert not validar_assinatura(corpo + b"x", cabecalho, "segredo", 1_700_000_100)
    assert not validar_assinatura(corpo, cabecalho, "outro", 1_700_000_100)
    assert not validar_assinatura(corpo, "lixo", "segredo", 1_700_000_100)
    assert not validar_assinatura(corpo, "", "segredo", 1_700_000_100)
    assert not validar_assinatura(corpo, cabecalho, "", 1_700_000_100)
