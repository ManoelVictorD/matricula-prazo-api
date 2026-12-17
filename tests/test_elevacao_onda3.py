# performance budget: p95 do motor com thresholds que reprovam (A86).
"""Snapshot + performance + frescor (elevação onda 3)."""

import json
import time
from datetime import date, timedelta
from pathlib import Path

from matricula_prazo_api.core.matricula import consultar_prazos

ROOT = Path(__file__).resolve().parent.parent


def _prazos():
    return consultar_prazos(uf="MG", referencia=date(2026, 12, 17))


def test_snapshot_prazos():
    esperado = json.loads(
        (ROOT / "tests" / "snapshots" / "prazos.json").read_text(encoding="utf-8")
    )
    atual = _prazos()
    resumo = {
        "total_janelas": atual["total_janelas"],
        "status": [j["status"] for j in atual["resultados"][0]["janelas"]],
        "chaves": sorted(atual.keys()),
    }
    assert resumo == esperado


def test_performance_motor_p95():
    tempos = []
    for _ in range(100):
        t0 = time.perf_counter()
        consultar_prazos(referencia=date(2026, 12, 17))
        tempos.append((time.perf_counter() - t0) * 1000)
    tempos.sort()
    assert tempos[int(len(tempos) * 0.95) - 1] < 500, f"p95 acima do orçamento: {tempos[-1]:.1f}ms"


def test_frescor_dentro_da_validade():
    meta = json.loads((ROOT / "data" / "frescor.json").read_text(encoding="utf-8"))
    vence = date.fromisoformat(meta["atualizado_em"]) + timedelta(days=meta["validade_dias"])
    assert date.today() <= vence, f"dados vencidos em {vence}: revisar a fonte"
