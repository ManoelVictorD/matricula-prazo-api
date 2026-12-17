"""mutation_check.py — mutação dirigida (elevação onda 3, 16/12/2026).

Lê mutation.config.json: mutantes reais em código de produção. Cada mutante
é aplicado, o comando de teste alvo roda e TEM que falhar (mutante morto);
o arquivo é restaurado e o hash conferido. Sobrevivente reprova o check.
Uso: python scripts/mutation_check.py [--config mutation.config.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mutação dirigida (onda 3).")
    parser.add_argument("--config", default="mutation.config.json")
    args = parser.parse_args(argv)
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    sobreviventes = 0
    erro_restauracao = False
    for mutante in config["mutantes"]:
        path = Path(mutante["arquivo"])
        original = path.read_bytes()
        texto = original.decode("utf-8")
        ocorrencias = texto.count(mutante["de"])
        if ocorrencias != 1:
            print(
                "ERRO: mutante %r: padrão ocorre %dx em %s (esperado 1)."
                % (mutante["nome"], ocorrencias, path)
            )
            return 2
        try:
            path.write_text(texto.replace(mutante["de"], mutante["para"]), encoding="utf-8")
            comando = [sys.executable if c == "{python}" else c for c in mutante["comando"]]
            resultado = subprocess.run(
                comando, capture_output=True, text=True, timeout=300, check=False
            )
            if resultado.returncode == 0:
                print(f"SOBREVIVEU: {mutante['nome']} ({path}) — teste alvo passou com o mutante.")
                sobreviventes += 1
            else:
                print(f"morto: {mutante['nome']} ({path})")
        finally:
            path.write_bytes(original)
            if (
                hashlib.sha256(path.read_bytes()).hexdigest()
                != hashlib.sha256(original).hexdigest()
            ):
                print(f"ERRO: restauração de {path} divergiu do original.")
                erro_restauracao = True
    if erro_restauracao:
        return 2
    score = 100 * (len(config["mutantes"]) - sobreviventes) / len(config["mutantes"])
    print(f"score de mutação dirigida: {score:.0f} (break {config.get('score_break', 100)})")
    if score < config.get("score_break", 100):
        return 1
    if sobreviventes:
        print(f"MUTAÇÃO NÃO PASSA: {sobreviventes} sobrevivente(s) de {len(config['mutantes'])}.")
        return 1
    print(
        f"OK: {len(config['mutantes'])}/{len(config['mutantes'])} mutantes mortos, "
        "arquivos restaurados e conferidos por hash."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
