# Configuração aprovada de construção: matricula-prazo-api

Registro de 2026-12-28, prática PW.6 do NIST SSDF, para a API em Python dos prazos de matrícula 2027 por estado e etapa.

## Configuração aprovada

- Python maior ou igual a 3.12, FastAPI e uvicorn pinados em requirements.txt, ferramentas de desenvolvimento em requirements-dev.txt.
- Ruff com regras E, F, W, I, B e S, mypy sobre src, pytest com cobertura em ramificações e piso de 93 por cento no pyproject.toml.
- CI com Gitleaks, Trivy, Semgrep, CodeQL, pip-audit, Socket para pip, SBOM, Scorecard, ZAP sobre a demonstração e revisão de dependências em pull request.
- Dockerfile sobe o uvicorn direto com factory do aplicativo e healthcheck próprio; a CLI tem comando servidor equivalente para uso local.
- Actions fixadas por SHA completo e lockfile de workflows conferido; nenhum segredo entra na imagem.
- O dado de prazos vive em data/prazos-matricula.json com fonte e data por janela e frescor conferido por workflow próprio; construção não busca secretaria estadual.

## Achados triados nesta passada

- Achado: nem a CLI nem o Dockerfile declaravam prazo de drenagem do uvicorn. Correção nesta passada: 15 segundos nos dois caminhos, provado por teste que relê as opções e o Dockerfile.
- Achado: estado sem dado confirmado devolve janela vazia com aviso, nunca prazo inventado. Decisão: comportamento mantido e coberto pela lista de verificação desta passada.
- Achado: nenhum pin foi alterado; trocar FastAPI ou uvicorn exige rodar a suíte de API e conferir o healthcheck da imagem.
