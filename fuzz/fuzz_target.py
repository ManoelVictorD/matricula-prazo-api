"""Fuzzing (A46): entrada arbitrária nunca quebra o motor de prazos."""

import sys
from datetime import date, timedelta

import atheris

sys.path.insert(0, "src")

from matricula_prazo_api.core.matricula import EntradaInvalida, consultar_prazos  # noqa: E402

UFS = ["MG", "RS", "SP", "XX", "", "x" * 50]
ETAPAS = [None, "confirmacao", "segunda-chamada", "formatura", ""]


def testar(dados: bytes) -> None:
    if len(dados) < 6:
        return
    uf = UFS[dados[0] % len(UFS)]
    etapa = ETAPAS[dados[1] % len(ETAPAS)]
    referencia = date(2026, 1, 1) + timedelta(days=int.from_bytes(dados[2:4], "big") % 1200)
    try:
        resultado = consultar_prazos(uf=uf or None, etapa=etapa, referencia=referencia)
    except EntradaInvalida:
        return
    assert resultado["total_janelas"] >= 0
    for item in resultado["resultados"]:
        if item["status_dado"] == "sem-dado-confirmado":
            assert item["janelas"] == []


if __name__ == "__main__":
    atheris.Setup(sys.argv, testar)
    atheris.Fuzz()
