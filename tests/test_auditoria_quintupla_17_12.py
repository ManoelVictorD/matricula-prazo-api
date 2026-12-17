"""Regressões nomeadas da auditoria quíntupla de 17/12/2026 (passadas 3/4).

Cada teste prende um defeito confirmado: fonte genérica sem URL por UF,
fail-closed só para o literal ``prod``, rate limit com despejo/O(n) e
sem cobrir /, /docs e /openapi.json, N/A indevido de IAST/pentest na
matriz, /docs quebrado pela CSP e rota crua no log de auditoria.
"""

import logging
from pathlib import Path
from urllib.parse import urlparse

import pytest
from fastapi.testclient import TestClient

from matricula_prazo_api.app import RateLimit, create_app
from matricula_prazo_api.config import Config
from matricula_prazo_api.core.dados import _validar_janela, ufs

RAIZ = Path(__file__).resolve().parent.parent


def test_fonte_de_cada_janela_tem_documento_e_url_da_uf():
    fontes = []
    for uf in ufs():
        for janela in uf["janelas"]:
            assert "https://" in janela["fonte"], f"{uf['uf']} sem URL oficial na fonte"
            assert "Secretarias estaduais" not in janela["fonte"]
            assert "sistema oficial da UF" not in janela["sistema_oficial"]
            fontes.append(janela["fonte"])
    assert len(fontes) == 9
    # Uma fonte por UF (MG/PA/RS repetem a da própria UF entre janelas).
    assert len(set(fontes)) == 6


def test_validacao_recusa_janela_sem_url_ou_etapa_desconhecida():
    base = {
        "etapa": "confirmacao",
        "rotulo": "Confirmação",
        "sistema_oficial": "Sistema X",
        "fonte": "Secretaria — calendário divulgado",
        "data_fonte": "2026-12-15",
        "documentos": ["Certidão"],
        "inicio": "2026-12-28",
        "fim": "2027-01-15",
    }
    with pytest.raises(ValueError, match="URL https"):
        _validar_janela("MG", base, frozenset({"confirmacao"}))
    com_url = {**base, "fonte": "SEE-MG: https://www.educacao.mg.gov.br/"}
    with pytest.raises(ValueError, match="etapa desconhecida"):
        _validar_janela("MG", {**com_url, "etapa": "formatura"}, frozenset({"confirmacao"}))
    with pytest.raises(ValueError, match="não é um objeto"):
        _validar_janela("MG", "texto", frozenset({"confirmacao"}))


@pytest.mark.parametrize("ambiente", ["production", "producao", "prd", "PROD"])
def test_apelido_de_producao_sem_chave_nao_sobe(monkeypatch, ambiente):
    monkeypatch.setenv("MATRICULA_ENV", ambiente)
    monkeypatch.delenv("MATRICULA_API_KEY", raising=False)
    monkeypatch.delenv("MATRICULA_DOCS", raising=False)
    with pytest.raises(RuntimeError, match="fail-closed"):
        Config.do_ambiente()
    with pytest.raises(RuntimeError, match="fail-closed"):
        Config(ambiente=ambiente)


def test_production_com_chave_nasce_sem_docs(monkeypatch):
    monkeypatch.setenv("MATRICULA_ENV", "production")
    monkeypatch.setenv("MATRICULA_API_KEY", "chave")
    monkeypatch.delenv("MATRICULA_DOCS", raising=False)
    cfg = Config.do_ambiente()
    assert cfg.producao and cfg.docs is False


def test_ambiente_desconhecido_nao_sobe(monkeypatch):
    monkeypatch.setenv("MATRICULA_ENV", "producaoo")
    monkeypatch.setenv("MATRICULA_API_KEY", "chave")
    with pytest.raises(RuntimeError, match="não é um ambiente conhecido"):
        Config.do_ambiente()


def test_rate_limit_rotacao_de_ip_nao_despeja_legitimo_nem_ganha_cota():
    limite = RateLimit(por_minuto=2, max_baldes=3)
    agora = 1_000.0
    assert limite.permitir("legitimo", agora)
    assert limite.permitir("legitimo", agora)
    assert not limite.permitir("legitimo", agora)
    # Rotação de IPs enche a tabela e cai no transbordo coletivo.
    for i in range(50):
        limite.permitir(f"ataque-{i}", agora)
    assert len(limite._baldes) <= 4  # teto + transbordo, sem crescer
    # O balde do legítimo continua existindo e limitado (não foi zerado
    # pelo despejo) e o transbordo também já estourou a cota coletiva.
    assert "legitimo" in limite._baldes
    assert not limite.permitir("legitimo", agora)
    assert not limite.permitir("ataque-novo", agora)
    # Depois da janela, os tokens recarregam.
    assert limite.permitir("legitimo", agora + 61)


def test_rate_limit_cobre_raiz_docs_e_openapi_mas_nao_health():
    c = TestClient(create_app(Config(rate_limit_por_minuto=2)))
    assert c.get("/").status_code == 200
    assert c.get("/openapi.json").status_code == 200
    assert c.get("/docs").status_code == 429
    assert c.get("/v1/ufs").status_code == 429
    assert c.get("/health").status_code == 200


def test_docs_funciona_com_csp_propria_e_resto_estrito():
    c = TestClient(create_app(Config()))
    docs = c.get("/docs")
    assert docs.status_code == 200
    assert "swagger" in docs.text.lower()

    # Parse da CSP por diretiva/token (nunca substring de URL — CodeQL
    # py/incomplete-url-substring-sanitization): a origem permitida tem de
    # ser exatamente scheme=https + host=cdn.jsdelivr.net, sem caminho.
    def origens(csp: str) -> set[tuple[str, str]]:
        achadas = set()
        for diretiva in csp.split(";"):
            for token in diretiva.split()[1:]:
                parsed = urlparse(token)
                if parsed.hostname:
                    achadas.add((parsed.scheme, parsed.hostname))
                    assert parsed.path in ("", "/"), token
        return achadas

    csp = docs.headers["content-security-policy"]
    # jsdelivr (script/style do Swagger) + tiangolo (favicon), nada alem.
    assert origens(csp) == {("https", "cdn.jsdelivr.net"), ("https", "fastapi.tiangolo.com")}
    assert "frame-ancestors 'none'" in csp
    assert c.get("/health").headers["content-security-policy"].startswith("default-src 'none';")
    assert origens(c.get("/v1/ufs").headers["content-security-policy"]) == set()


def test_matriz_sem_na_indevido_iast_pentest():
    matriz = (RAIZ / "docs" / "MATRIZ-TESTES.md").read_text(encoding="utf-8")
    for camada in ("IAST", "Pentest"):
        linha = next(x for x in matriz.splitlines() if f"| {camada} |" in x)
        assert "N/A —" not in linha and "N/A autenticado" not in linha
        assert "Aplicável" in linha


def test_log_de_auditoria_nao_carrega_texto_da_url(caplog):
    c = TestClient(create_app(Config()))
    with caplog.at_level(logging.INFO, logger="matricula_prazo_api.auditoria"):
        c.get("/v1/ufs/dado-pessoal-digitado")
        c.get("/rota-qualquer-com-dado-pessoal")
    linhas = [r.message for r in caplog.records]
    assert all("dado-pessoal" not in linha for linha in linhas)
    assert any('"rota": "/v1/ufs/{uf}"' in linha for linha in linhas)
    assert any('"rota": "outra"' in linha for linha in linhas)
