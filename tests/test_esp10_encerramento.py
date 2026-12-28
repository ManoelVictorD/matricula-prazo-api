"""ESP-10 (2026-12-28): drenagem declarada na CLI e no Dockerfile."""

from pathlib import Path

from matricula_prazo_api.cli import PRAZO_DRENAGEM_SEGUNDOS, opcoes_do_servidor

RAIZ = Path(__file__).resolve().parents[1]


def test_prazo_de_drenagem_declarado():
    assert PRAZO_DRENAGEM_SEGUNDOS == 15
    opcoes = opcoes_do_servidor(8000)
    assert opcoes["timeout_graceful_shutdown"] == 15
    assert opcoes["factory"] is True
    assert opcoes["port"] == 8000


def test_dockerfile_carrega_o_mesmo_prazo():
    dockerfile = (RAIZ / "Dockerfile").read_text(encoding="utf-8")
    assert '"--timeout-graceful-shutdown", "15"' in dockerfile
