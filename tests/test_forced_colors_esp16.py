"""ESP-16/ESP-20, resolucao integral 23/12/2026: cores forcadas com
cores do sistema e foco visivel, na suite que o CI ja roda."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_forced_colors_substancial_com_cores_do_sistema():
    css = (RAIZ / "demo/elevacao-a11y.css").read_text(encoding="utf-8")
    assert "@media (forced-colors: active)" in css
    bloco = css[css.index("@media (forced-colors: active)") :]
    assert len(bloco) > 700
    for trecho in (
        "background: Canvas",
        "color: CanvasText",
        "color: LinkText",
        "background: ButtonFace",
        "color: ButtonText",
        "background: Field",
        "color: FieldText",
        "color: GrayText",
        ":focus-visible",
        "outline: 3px solid Highlight",
        "forced-color-adjust: auto",
        "::selection",
    ):
        assert trecho in bloco, trecho
    assert "forced-color-adjust: none" not in css


def test_runbook_operacao_completo_sem_travessao():
    rb = (RAIZ / "RUNBOOK.md").read_text(encoding="utf-8")
    for secao in (
        "## Escopo",
        "## Subida local",
        "## Publicação",
        "## Saúde e verificação",
        "## Incidente",
        "## Rollback",
        "## Contatos e papéis",
    ):
        assert secao in rb
    assert "\u2014" not in rb
    assert "canarytoken" not in rb.lower()
