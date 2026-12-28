"""CLI do matricula-prazo-api: ufs, etapas, prazos, metodologia e servidor."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from typing import Any

from .core.dados import etapas, metadados, ufs
from .core.matricula import EntradaInvalida, consultar_prazos, metodologia

# ESP-10 (2026-12-28): prazo de drenagem do uvicorn ao receber
# SIGTERM ou SIGINT, igual na CLI e no Dockerfile. A consulta roda
# sobre a base versionada em memória, sem chamada externa, então 15
# segundos terminam a resposta em andamento sem segurar a troca de
# versão.
PRAZO_DRENAGEM_SEGUNDOS = 15


def opcoes_do_servidor(porta: int) -> dict[str, Any]:
    """Opções aprovadas do uvicorn, incluindo a drenagem graciosa."""
    return {
        "factory": True,
        "host": "127.0.0.1",
        "port": porta,
        "timeout_graceful_shutdown": PRAZO_DRENAGEM_SEGUNDOS,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="matricula-prazo-api",
        description="Prazos de matrícula 2027 por UF e etapa, com fonte e data.",
    )
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("ufs", help="lista as 27 UFs e o status do dado de cada uma")
    sub.add_parser("etapas", help="lista as etapas de matrícula suportadas")
    sub.add_parser("metodologia", help="metodologia, fonte e versão dos dados")
    p = sub.add_parser("prazos", help="consulta janelas por UF/etapa")
    p.add_argument("--uf", default=None, help="sigla da UF (ex.: MG)")
    p.add_argument("--etapa", default=None, help="etapa (ex.: confirmacao)")
    p.add_argument("--referencia", default=None, help="hoje simulado AAAA-MM-DD")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p_srv = sub.add_parser("servidor", help="sobe a API HTTP")
    p_srv.add_argument("--porta", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.comando == "ufs":
        meta = metadados()
        print(f"Base embarcada {meta['versao_dados']} ({meta['atualizado_em']})")
        for item in ufs():
            print(
                f"{item['uf']}  {item['nome']}  {item['status_dado']}"
                f"  {len(item['janelas'])} janela(s)"
            )
        return 0
    if args.comando == "etapas":
        for item in etapas():
            print(f"{item['slug']}  {item['nome']}")
        return 0
    if args.comando == "metodologia":
        print(json.dumps(metodologia(), ensure_ascii=False, indent=2))
        return 0
    if args.comando == "prazos":
        try:
            referencia = date.fromisoformat(args.referencia) if args.referencia else None
            resultado = consultar_prazos(uf=args.uf, etapa=args.etapa, referencia=referencia)
        except (ValueError, EntradaInvalida) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        else:
            for uf in resultado["resultados"]:
                print(f"{uf['uf']} — {uf['nome']} ({uf['status_dado']})")
                if uf["nota"]:
                    print(f"  {uf['nota']}")
                for j in uf["janelas"]:
                    print(
                        f"  [{j['status']}] {j['rotulo']}: {j['inicio'] or '?'} a {j['fim'] or '?'}"
                        f" — {j['sistema_oficial']} (fonte {j['data_fonte']})"
                    )
            print(resultado["aviso"])
        return 0
    if args.comando == "servidor":
        import uvicorn

        uvicorn.run("matricula_prazo_api.app:create_app", **opcoes_do_servidor(args.porta))
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
