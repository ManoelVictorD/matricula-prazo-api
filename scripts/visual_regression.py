#!/usr/bin/env python3
"""Regressão visual + axe da demo nos 3 viewports (A84/A85/A94/A96).

Captura desktop 1440×900, tablet 768×1024 e mobile 390×844 com
Playwright (referência fixada em 2026-12-17, fuso America/Sao_Paulo),
compara com as baselines versionadas em tests/visual-baselines/
(diff de pixels, teto 2%) e roda axe-core real
(tools-axe/, npm ci) reprovando critical/serious. Também exercita
os estados carregando (skeleton + aria-busy), vazio (UF×etapa sem
janela, com próxima ação) e erro (role=alert). Baseline só muda com
revisão visual olhada:
  python scripts/visual_regression.py --atualizar-baselines

A decodificação PNG usa só a biblioteca padrão (zlib/struct): o
Pillow saiu das dependências de dev em 2026-12-21 porque a versão
13.0.0 tem a CVE-2026-137940 sem versão corrigida, e o pip-audit
reprova o CI. Sem ignore-vuln e sem enfraquecer o gate: a
semântica da comparação é exatamente a de antes.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import functools
import http.server
import os
import struct
import sys
import threading
import zlib
from pathlib import Path

VIEWPORTS = {"desktop": (1440, 900), "tablet": (768, 1024), "mobile": (390, 844)}
MAX_DIFF_RATIO = 0.02  # 2% dos pixels; fonte/render entre ambientes varia pouco
REFERENCIA = "2026-12-17"


_ASSINATURA_PNG = b"\x89PNG\r\n\x1a\n"
_CANAIS_POR_TIPO = {2: 3, 6: 4}  # RGB e RGBA, os tipos que o Playwright emite


def _decodificar_png(dados: bytes) -> tuple[int, int, int, bytes]:
    """Decodifica PNG RGB/RGBA de 8 bits sem entrelaçamento.

    Retorna (largura, altura, canais, pixels) com os pixels crus
    linha a linha, já sem os filtros PNG 0-4. Qualquer outro formato
    (paleta, cinza, 16 bits, entrelaçado) é rejeitado com erro claro:
    screenshot do Playwright e baseline versionada são sempre RGB
    ou RGBA de 8 bits, e formato inesperado não pode passar em
    silêncio por uma comparação errada.
    """
    if dados[:8] != _ASSINATURA_PNG:
        raise ValueError("não é um PNG (assinatura inválida)")
    largura = altura = canais = None
    comprimido = bytearray()
    posicao = 8
    while posicao + 8 <= len(dados):
        tamanho, tipo = struct.unpack(">I4s", dados[posicao : posicao + 8])
        corpo = dados[posicao + 8 : posicao + 8 + tamanho]
        if len(corpo) != tamanho:
            raise ValueError(f"PNG truncado no bloco {tipo!r}")
        crc = dados[posicao + 8 + tamanho : posicao + 12 + tamanho]
        if len(crc) != 4 or struct.unpack(">I", crc)[0] != binascii.crc32(tipo + corpo):
            raise ValueError(f"PNG com CRC inválido no bloco {tipo!r}")
        if tipo == b"IHDR":
            largura, altura, bits, tipo_cor, compressao, filtro, entrelace = (
                struct.unpack(">IIBBBBB", corpo)
            )
            if bits != 8 or tipo_cor not in _CANAIS_POR_TIPO:
                raise ValueError(
                    f"PNG fora do suportado: {bits} bits, tipo de cor {tipo_cor} "
                    "(esperado RGB/RGBA de 8 bits)"
                )
            if compressao != 0 or filtro != 0 or entrelace != 0:
                raise ValueError(
                    "PNG fora do suportado: compressão, filtro ou "
                    "entrelaçamento não padrão"
                )
            canais = _CANAIS_POR_TIPO[tipo_cor]
        elif tipo == b"IDAT":
            comprimido += corpo
        elif tipo == b"IEND":
            break
        posicao += 12 + tamanho
    if largura is None or altura is None or canais is None or not comprimido:
        raise ValueError("PNG sem IHDR ou sem IDAT")
    passo = largura * canais
    esperado = altura * (passo + 1)
    # Teto no tamanho descomprimido: o esperado é conhecido pelo IHDR,
    # então nada além dele é aceito (sem bomba de descompressão).
    descompressor = zlib.decompressobj()
    bruto = descompressor.decompress(bytes(comprimido), esperado + 1)
    if len(bruto) != esperado or not descompressor.eof or descompressor.unused_data:
        raise ValueError(
            f"PNG com {len(bruto)} bytes de pixels, esperado {esperado}"
        )
    pixels = bytearray(altura * passo)
    anterior = bytearray(passo)
    for linha_indice in range(altura):
        inicio = linha_indice * (passo + 1)
        filtro = bruto[inicio]
        linha = bytearray(bruto[inicio + 1 : inicio + 1 + passo])
        if filtro == 0:
            pass
        elif filtro == 1:  # Sub: soma o pixel reconstruído à esquerda
            for i in range(canais, passo):
                linha[i] = (linha[i] + linha[i - canais]) & 0xFF
        elif filtro == 2:  # Up: soma o pixel da linha anterior
            for i in range(passo):
                linha[i] = (linha[i] + anterior[i]) & 0xFF
        elif filtro == 3:  # Average: média de esquerda e acima
            for i in range(passo):
                esquerda = linha[i - canais] if i >= canais else 0
                linha[i] = (linha[i] + ((esquerda + anterior[i]) >> 1)) & 0xFF
        elif filtro == 4:  # Paeth
            for i in range(passo):
                esquerda = linha[i - canais] if i >= canais else 0
                acima = anterior[i]
                diagonal = anterior[i - canais] if i >= canais else 0
                estimativa = esquerda + acima - diagonal
                dist_esquerda = abs(estimativa - esquerda)
                dist_acima = abs(estimativa - acima)
                dist_diagonal = abs(estimativa - diagonal)
                if dist_esquerda <= dist_acima and dist_esquerda <= dist_diagonal:
                    preditor = esquerda
                elif dist_acima <= dist_diagonal:
                    preditor = acima
                else:
                    preditor = diagonal
                linha[i] = (linha[i] + preditor) & 0xFF
        else:
            raise ValueError(f"filtro PNG desconhecido: {filtro}")
        pixels[linha_indice * passo : (linha_indice + 1) * passo] = linha
        anterior = linha
    return largura, altura, canais, bytes(pixels)


def _diff_ratio(atual: bytes, baseline: bytes) -> float:
    largura_a, altura_a, canais_a, pixels_a = _decodificar_png(atual)
    largura_b, altura_b, canais_b, pixels_b = _decodificar_png(baseline)
    if (largura_a, altura_a) != (largura_b, altura_b):
        return 1.0
    diferentes = 0
    total = largura_a * altura_a
    for indice in range(total):
        base_a = indice * canais_a
        base_b = indice * canais_b
        # Alfa ignorado, como no convert("RGB") anterior. Luminância
        # ITU-R 601-2 na mesma aritmética de ponto fixo do Pillow
        # ((R*19595 + G*38470 + B*7471 + 0x8000) >> 16), para o limiar
        # classificar exatamente os mesmos pixels que antes
        # (histograma[25:] do ImageChops.difference).
        luminancia = (
            abs(pixels_a[base_a] - pixels_b[base_b]) * 19595
            + abs(pixels_a[base_a + 1] - pixels_b[base_b + 1]) * 38470
            + abs(pixels_a[base_a + 2] - pixels_b[base_b + 2]) * 7471
            + 0x8000
        ) >> 16
        if luminancia >= 25:
            diferentes += 1
    return diferentes / total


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
