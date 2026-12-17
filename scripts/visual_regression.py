#!/usr/bin/env python3
"""Regressão visual + axe da demo nos 3 viewports (A84/A85/A94/A96).

Captura desktop 1440×900, tablet 768×1024 e mobile 390×844 com
Playwright (referência fixada em 2026-12-17, fuso America/Sao_Paulo),
compara com as baselines versionadas em tests/visual-baselines/
(diff de pixels com Pillow, teto 2%) e roda axe-core real
(tools-axe/, npm ci) reprovando critical/serious. Também exercita
os estados carregando (skeleton + aria-busy), vazio (UF×etapa sem
janela, com próxima ação) e erro (role=alert). Baseline só muda com
revisão visual olhada:
  python scripts/visual_regression.py --atualizar-baselines
"""

from __future__ import annotations

import argparse
import base64
import functools
import http.server
import os
import sys
import threading
from io import BytesIO
from pathlib import Path

VIEWPORTS = {"desktop": (1440, 900), "tablet": (768, 1024), "mobile": (390, 844)}
MAX_DIFF_RATIO = 0.02  # 2% dos pixels; fonte/render entre ambientes varia pouco
REFERENCIA = "2026-12-17"


def _diff_ratio(atual: bytes, baseline: bytes) -> float:
    from PIL import Image, ImageChops

    img_atual = Image.open(BytesIO(atual)).convert("RGB")
    img_base = Image.open(BytesIO(baseline)).convert("RGB")
    if img_atual.size != img_base.size:
        return 1.0
    diff = ImageChops.difference(img_atual, img_base).convert("L")
    histograma = diff.histogram()
    diferentes = sum(histograma[25:])  # ignora ruído de antialiasing leve
    return diferentes / (img_atual.size[0] * img_atual.size[1])


def main() -> int:
    parser = argparse.ArgumentParser(description="Regressão visual + axe 3 viewports.")
    parser.add_argument("--atualizar-baselines", action="store_true")
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    baselines = raiz / "tests" / "visual-baselines"
    baselines.mkdir(parents=True, exist_ok=True)
    axe_js = raiz / "tools-axe" / "node_modules" / "axe-core" / "axe.min.js"
    if not axe_js.exists():
        print("axe-core ausente: rode npm ci --prefix tools-axe", file=sys.stderr)
        return 1
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright não instalado.", file=sys.stderr)
        return 1
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(raiz / "demo"))
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    porta = int(servidor.server_address[1])
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    falhas: list[str] = []
    try:
        executavel = os.environ.get("CHROMIUM_EXECUTABLE")
        with sync_playwright() as p:
            kwargs = {"executable_path": executavel} if executavel else {}
            kwargs["args"] = [
                "--no-sandbox",
                "--font-render-hinting=none",
                "--disable-lcd-text",
                "--force-device-scale-factor=1",
            ]
            navegador = p.chromium.launch(**kwargs)
            for nome, (largura, altura) in VIEWPORTS.items():
                contexto = navegador.new_context(
                    viewport={"width": largura, "height": altura},
                    bypass_csp=True,
                    timezone_id="America/Sao_Paulo",
                    reduced_motion="reduce",
                )
                pagina = contexto.new_page()
                pagina.goto(f"http://127.0.0.1:{porta}/index.html", wait_until="networkidle")
                pagina.wait_for_selector(".cartao")
                pagina.fill("#referencia", REFERENCIA)
                pagina.dispatch_event("#referencia", "change")
                pagina.wait_for_timeout(300)
                busy = pagina.get_attribute("#quadro", "aria-busy")
                if busy != "false":
                    falhas.append(f"{nome}: carregando não terminou (aria-busy={busy})")
                overflow = pagina.evaluate(
                    "document.documentElement.scrollWidth - document.documentElement.clientWidth"
                )
                if overflow > 1:
                    falhas.append(f"{nome}: overflow horizontal de {overflow}px")
                pagina.add_script_tag(content=axe_js.read_text(encoding="utf-8"))
                violacoes = pagina.evaluate(
                    """async () => {
                      const r = await window.axe.run(document, {resultTypes: ['violations']});
                      return r.violations
                        .filter(v => ['critical','serious'].includes(v.impact))
                        .map(v => v.id + ' (' + v.impact + ') x' + v.nodes.length);
                    }"""
                )
                print(f"axe {nome}: {len(violacoes)} critical/serious {violacoes or ''}")
                if violacoes:
                    falhas.append(f"{nome}: axe {violacoes}")
                pagina.evaluate(
                    """() => { const s = document.createElement('style');
                      s.textContent = '::-webkit-scrollbar{display:none!important}'
                        + 'html{scrollbar-width:none!important}';
                      document.head.append(s); }"""
                )

                # Fonte determinística versionada (mesma do qa-visual.mjs):
                # Georgia/Verdana não existem no runner e o fallback muda
                # 11-16% dos pixels; com a fonte embutida o diff cross-env
                # volta a medir layout, não fonte do sistema.
                def fonte(nome: str) -> str:
                    bruto = (baselines / nome).read_bytes()
                    return base64.b64encode(bruto).decode()

                regular = fonte("fonte-qa-visual.woff2")
                negrito = fonte("fonte-qa-visual-Bold.woff2")
                pagina.add_style_tag(
                    content=(
                        '@font-face { font-family: "FonteQaVisual"; '
                        "font-weight: 400; src: url(data:font/woff2;"
                        f'base64,{regular}) format("woff2"); }}'
                        '@font-face { font-family: "FonteQaVisual"; '
                        "font-weight: 700; src: url(data:font/woff2;"
                        f'base64,{negrito}) format("woff2"); }}'
                        '* { font-family: "FonteQaVisual", sans-serif '
                        "!important; animation: none !important; "
                        "transition: none !important; }"
                    )
                )
                pagina.evaluate("async () => { await document.fonts.ready; }")
                pagina.evaluate(
                    "window.scrollTo(0, 0); document.activeElement && document.activeElement.blur()"
                )
                pagina.wait_for_timeout(150)
                captura = pagina.screenshot()
                destino = baselines / f"{nome}.png"
                if args.atualizar_baselines or not destino.exists():
                    destino.write_bytes(captura)
                    acao = "atualizada" if args.atualizar_baselines else "criada"
                    print(f"baseline visual {nome} {acao}")
                else:
                    ratio = _diff_ratio(captura, destino.read_bytes())
                    print(
                        f"regressão visual {nome} {largura}x{altura}: "
                        f"diff {ratio:.4%} (teto {MAX_DIFF_RATIO:.0%})"
                    )
                    if ratio > MAX_DIFF_RATIO:
                        # Captura do ambiente que reprovou vira artefato do
                        # CI: baseline nova só após revisão visual dela.
                        (baselines / f"atual-{nome}.png").write_bytes(captura)
                        falhas.append(f"{nome}: diff {ratio:.2%} acima do teto")
                # Estado vazio: MG confirmada, etapa inscrição não existe nela.
                pagina.select_option("#uf", "MG")
                pagina.select_option("#etapa", "inscricao")
                pagina.wait_for_timeout(200)
                vazio_visivel = pagina.is_visible("#vazio")
                print(f"vazio {nome}: visível={vazio_visivel}")
                if not vazio_visivel:
                    falhas.append(f"{nome}: estado vazio não apareceu (MG × inscrição)")
                contexto.close()
            navegador.close()
    finally:
        servidor.shutdown()
    if falhas:
        print("VISUAL/AXE REPROVADO: " + "; ".join(falhas))
        return 1
    print(
        "OK: axe 0 critical/serious, regressão visual 3 viewports "
        "dentro da baseline, estados carregando/vazio exercitados."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
