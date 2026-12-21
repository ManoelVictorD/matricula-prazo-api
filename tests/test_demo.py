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



def test_demo_cls_selects_pre_renderizados_e_resumo_reservado():
    # Regressão AUD-04 (21/12/2026): selects vazios alargavam ao receber
    # as opções de demo-data.json e empurravam vizinhos e a seção do
    # quadro (CLS 0,101 no tablet, 0,213 em 1920px). As opções nascem
    # pré-renderizadas no HTML, espelhando demo-data.json, o script
    # repopula preservando a escolha, a linha do resumo tem altura
    # reservada e o skeleton faz a seção da API nascer abaixo da dobra.
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    js = (DEMO / "app.js").read_text(encoding="utf-8")
    css = (DEMO / "styles.css").read_text(encoding="utf-8")
    demo = json.loads((DEMO / "demo-data.json").read_text(encoding="utf-8"))
    for item in demo["ufs"]:
        assert f'<option value="{item["uf"]}">{item["uf"]} — {item["nome"]}</option>' in html
    for etapa in demo["etapas"]:
        assert f'<option value="{etapa["slug"]}">{etapa["nome"]}</option>' in html
    assert "replaceChildren" in js and "ufEscolhida" in js and "etapaEscolhida" in js
    assert ".resumo{font-style:italic;color:var(--tinta-fraca);min-height:1.5em" in css
    assert ".estado-carregando{color:var(--tinta-fraca);min-height:26rem}" in css
