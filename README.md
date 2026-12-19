# matricula-prazo-api

**Matrícula 2027 não tem calendário nacional.** Cada estado tem sistema, etapa e prazo
próprios — e a família que perde a confirmação presencial perde a vaga do filho. Esta API
livre junta as janelas de inscrição, pré-matrícula, rematrícula, resultado, confirmação e
2ª chamada por UF e etapa, com sistema oficial, documentos, **fonte e data em cada
prazo**, webhook assinado de abertura/fechamento, cache com ETag e auditoria sem dado
pessoal.

> **Confira sempre na secretaria estadual de Educação da sua UF e na escola.** O
> calendário pode mudar por portaria. UF marcada `sem-dado-confirmado` não tem prazo
> inventado aqui: procure o canal oficial da secretaria.

**Demo (quadro de avisos da secretaria):** https://manoelvictord.github.io/matricula-prazo-api/

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## O que a base traz hoje (dados 2026.12.17-1)

6 UFs com janela confirmada por fonte de 15/12/2026 (secretarias estaduais de Educação,
calendários de matrícula 2027 divulgados em dezembro de 2026); as outras 21 UFs aparecem
honestamente como `sem-dado-confirmado`, sem nenhuma data estimada.

| UF | Janela | Período |
|---|---|---|
| MG | Resultado do Sucem | 15/12/2026 |
| MG | Matrícula (confirmação presencial) — Sucem | 28/12/2026 a 15/01/2027 |
| RJ | Resultado da matrícula | a partir de 17/12/2026 |
| RS | Confirmação da 1ª chamada | até 18/12/2026 |
| RS | 2ª chamada e transferências | 13/12/2026 a 06/01/2027 |
| PA | Rematrícula | 16/12 a 23/12/2026 |
| PA | Novos alunos (inscrição) | 11/01 a 24/01/2027 |
| AL | Pré-matrícula | 12/12 a 30/12/2026 |
| MS | Pré-matrícula | até 06/01/2027 |

Lado que a fonte não confirma fica `null` na resposta (ex.: RJ sem data final confirmada;
RS/MS sem início confirmado) — o status diz isso com todas as letras
(`aberta-sem-data-final-confirmada`, `aberta-inicio-nao-confirmado`).

## API

```bash
pip install -r requirements.txt
python -m matricula_prazo_api servidor --porta 8000
```

| Rota | O que devolve |
|---|---|
| `GET /v1/prazos?uf=MG&etapa=confirmacao&referencia=2026-12-17` | Janelas filtradas com status, urgência, dias para abrir/fechar, sistema oficial, documentos, fonte e data |
| `GET /v1/ufs` | As 27 UFs e o status do dado de cada uma |
| `GET /v1/ufs/{uf}` | Todas as janelas da UF (ou `sem-dado-confirmado`) |
| `GET /v1/etapas` | Etapas suportadas |
| `GET /v1/metodologia` | Metodologia, natureza e versão dos dados |
| `POST /v1/webhook/janelas` | Eventos de abertura/fechamento (7, 1 e 0 dias antes), corpo canônico e assinatura HMAC quando há segredo |
| `POST /v1/webhook/validar` | Valida `X-Matricula-Assinatura` com tolerância anti-replay de 5 minutos |
| `GET /openapi.json` | OpenAPI (desligado por padrão em produção) |
| `GET /health` | Saúde e versão |

GET público de calendário responde com `Cache-Control: public, max-age=300` e `ETag`
forte (`If-None-Match` igual devolve 304). Auditoria: uma linha JSON por pedido com
método, rota, status e duração — sem query string, sem corpo, sem IP, sem dado pessoal.

CLI sem servidor:

```bash
python -m matricula_prazo_api ufs
python -m matricula_prazo_api prazos --uf MG --etapa confirmacao --referencia 2026-12-17
python -m matricula_prazo_api prazos --uf RS --json
```

## Configuração

Variáveis de ambiente (ver `.env.example`): `MATRICULA_ENV`, `MATRICULA_API_KEY`
(obrigatória em `prod` — fail-closed; protege os POST de webhook),
`MATRICULA_WEBHOOK_SECRET`, `MATRICULA_RATE_LIMIT_PER_MINUTE`,
`MATRICULA_MAX_BODY_BYTES`, `MATRICULA_DOCS`, `MATRICULA_DADOS`.
Docker: `docker compose up` (somente leitura, sem capabilities, usuário sem privilégio).

## Segurança e qualidade

Entrada hostil tratada como hostil: validação de domínio, teto de corpo em fluxo
(inclusive chunked), rate limit por IP com memória limitada, headers de segurança, erro
genérico sem eco da entrada (inclusive no 422), nenhum dado pessoal coletado, gravado ou
logado, webhook sem persistência e sem chamada a URL de terceiro (sem SSRF por desenho).
CI bloqueante: lint, testes com cobertura travada, mutação dirigida, frescor de dados,
pip-audit, Gitleaks, TruffleHog, Semgrep, CodeQL, Trivy, ZAP, Scorecard, fuzz, SBOM e
console silencioso da demo. Ver `THREAT-MODEL.md`, `docs/MATRIZ-TESTES.md`,
`docs/DESIGN.md`, `docs/AUDITORIA-NASCIMENTO.md` e `docs/INCIDENT-RESPONSE.md`.

- **Canary token (A49) plantado em 17/12/2026:** https://fgjtgl65sing6qvm25idtvl5r.canarytokens.com/ —
  tripwire de detecção (web bug, memo conforme o repositório); se
  alguém acessar, o alerta chega ao e-mail do mantenedor. Nunca
  acessada por nós; a trava `canary-trava` confere a presença aqui e
  no THREAT-MODEL sem acessar a URL.

## Licença

MIT — ver `LICENSE`. Autor: Manoel Victor Duarte.

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
