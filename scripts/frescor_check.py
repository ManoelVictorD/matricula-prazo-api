"""frescor_check.py — frescor de dados (elevação onda 3, 16/12/2026).

Lê data/frescor.json (atualizado_em, validade_dias, fonte, natureza) e
FALHA quando a validade vence. Roda no CI e no atualiza-dados.yml.
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    caminho = (
        Path((argv or sys.argv[1:])[0]) if (argv or sys.argv[1:]) else Path("data/frescor.json")
    )
    meta = json.loads(caminho.read_text(encoding="utf-8"))
    for campo in ("atualizado_em", "validade_dias", "fonte", "natureza"):
        if not meta.get(campo):
            print(f"ERRO: {caminho} sem campo obrigatório {campo}.")
            return 1
    atualizado = date.fromisoformat(meta["atualizado_em"])
    vence = atualizado + timedelta(days=int(meta["validade_dias"]))
    print(
        f"dados: atualizado_em={meta['atualizado_em']} "
        f"validade={meta['validade_dias']}d vence={vence} fonte={meta['fonte']}"
    )
    if date.today() > vence:
        print(
            "FRESCOR NÃO PASSA: dados vencidos — revisar a fonte, atualizar e registrar nova data."
        )
        return 1
    print("OK: dados dentro da validade.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
