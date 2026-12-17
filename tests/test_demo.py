"""Demo estática espelha os dados embarcados e a identidade própria."""

import json
import re
from pathlib import Path

from matricula_prazo_api.core.dados import ufs

RAIZ = Path(__file__).resolve().parent.parent
DEMO = RAIZ / "demo"


def test_demo_data_espelha_ufs():
    demo = json.loads((DEMO / "demo-data.json").read_text(encoding="utf-8"))
    assert [u["uf"] for u in demo["ufs"]] == [u["uf"] for u in ufs()]
    for demo_uf, real in zip(demo["ufs"], ufs(), strict=True):
        assert demo_uf["janelas"] == real["janelas"]
        assert demo_uf["status_dado"] == real["status_dado"]


def test_demo_sem_html_injetado():
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    assert "textContent" in js and "createElement" in js
    assert "inner" + "HTML" not in js  # saída só via textContent (anti-XSS)
    assert "console." not in js


def test_demo_sem_recursos_externos():
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    assert not re.search(r'(?:src|href)="https?://', html)
    assert "Content-Security-Policy" in html
    assert "matricula-prazo-api" in html
    assert "sem dado confirmado" in html


def test_demo_identidade_propria():
    css = (DEMO / "styles.css").read_text(encoding="utf-8")
    assert "#1E3A6E" in css and "#B3271E" in css and "#F2B705" in css
    for proibida in ("#0A1628", "#00D4B8", "#FFB020", "#7A1E2B"):
        assert proibida not in css


def test_demo_estados_carregando_vazio_erro():
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    assert 'data-estado="carregando"' in html and 'aria-busy="true"' in html
    assert "skeleton-cartao" in html
    assert 'data-estado="vazio"' in html and "Troque a UF ou a etapa" in html
    assert 'setAttribute("aria-busy", "false")' in js
    assert 'role="alert"' in html  # erro com recuperação (recarregar/trocar filtro)
