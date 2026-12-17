"""CLI: ufs, etapas, prazos, metodologia e erros."""

import json

from matricula_prazo_api.cli import main


def test_cli_ufs(capsys):
    assert main(["ufs"]) == 0
    saida = capsys.readouterr().out
    assert "MG" in saida and "sem-dado-confirmado" in saida


def test_cli_etapas(capsys):
    assert main(["etapas"]) == 0
    assert "confirmacao" in capsys.readouterr().out


def test_cli_prazos_texto(capsys):
    assert main(["prazos", "--uf", "MG", "--referencia", "2026-12-17"]) == 0
    saida = capsys.readouterr().out
    assert "Sucem" in saida and "2026-12-28" in saida


def test_cli_prazos_json(capsys):
    assert (
        main(
            [
                "prazos",
                "--uf",
                "RS",
                "--etapa",
                "segunda-chamada",
                "--referencia",
                "2026-12-17",
                "--json",
            ]
        )
        == 0
    )
    corpo = json.loads(capsys.readouterr().out)
    assert corpo["resultados"][0]["janelas"][0]["fim"] == "2027-01-06"


def test_cli_metodologia(capsys):
    assert main(["metodologia"]) == 0
    assert json.loads(capsys.readouterr().out)["total_ufs"] == 27


def test_cli_erro(capsys):
    assert main(["prazos", "--uf", "XX"]) == 2
    assert main(["prazos", "--referencia", "17/12/2026"]) == 2
    assert "Erro" in capsys.readouterr().err


def test_cli_sem_comando(capsys):
    assert main([]) == 0
    assert "matricula-prazo-api" in capsys.readouterr().out
