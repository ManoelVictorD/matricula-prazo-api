# Matriz de testes — matricula-prazo-api

Todas as camadas possíveis, cada uma com teste/evidência ou N/A justificado por
superfície inexistente — nunca por improbabilidade.

| # | Camada | Teste / evidência / N/A |
|---|---|---|
| 1 | Unidade | Suíte pytest (motor, API, CLI, demo, adversarial) em CI bloqueante |
| 2 | Componente | Motor isolado por função (status, urgência, assinatura) sem HTTP |
| 3 | Integração | API + núcleo + dados via TestClient; CLI sobre o mesmo núcleo |
| 4 | Contrato/API | OpenAPI testado ligado e desligado; rotas conferidas no spec |
| 5 | Sistema | CLI e API devolvem a mesma janela MG 28/12/2026–15/01/2027 |
| 6 | E2E/UI | Demo no Chromium headless (console_check) clicando exemplos e buscando |
| 7 | Acessibilidade | Axe-core real no Chromium 0 critical/serious nos 3 viewports (scripts/visual_regression.py + tools-axe no CI); HTML semântico, labels, foco visível, contraste |
| 8 | Visual/regressão | Regressão visual com baselines versionadas (tests/visual-baselines/, referência fixada) nos 3 viewports no CI + screenshots olhados; identidade por teste |
| 9 | Performance | p95 do motor com orçamento de 500 ms em teste; demo sem recurso externo |
| 10 | Carga | Rate limit por IP testado (429) |
| 11 | Estresse | Teto de corpo (413), listas fechadas de UF/etapa, referência fora do intervalo |
| 12 | Soak | Rate limit token bucket O(1), teto de baldes sem despejo e balde de transbordo testados (rotação de IP não zera balde legítimo) |
| 13 | Spike | 429 com recuperação automática da janela deslizante |
| 14 | SAST | Semgrep + CodeQL security-extended bloqueantes |
| 15 | DAST | ZAP baseline contra a demo publicada (gate em HIGH) |
| 16 | IAST | Aplicável (superfície HTTP existe): suíte adversarial + TestClient executam o app instrumentado com cobertura de branch (fail_under=93) e auditoria JSON conferida em teste; agente IAST dedicado em runtime é item aberto nomeado, nunca N/A |
| 17 | SCA | pip-audit, Trivy fs+imagem, Socket, Dependabot com cooldown, SBOM CycloneDX |
| 18 | Secret scan | Gitleaks + TruffleHog verified,unknown + pre-commit + push protection |
| 19 | Fuzz | Atheris no CI sobre o motor |
| 20 | Pentest | Aplicável (API pública + webhook assinado): pentest caixa-preta scriptado em `tests/test_adversarial.py` + DAST ZAP; pentest autenticado manual (chave de API + assinatura HMAC) é item aberto nomeado com a superfície descrita, nunca N/A |
| 21 | Mutação | `scripts/mutation_check.py`, 3 mutantes, score_break 100, no CI |
| 22 | Property-based | Invariantes no fuzz (sem-dado nunca tem janela) |
| 23 | Snapshot | Resposta MG fixada em `tests/snapshots/prazos.json` |
| 24 | Compatibilidade | Python 3.12; demo sem framework em Chromium |
| 25 | Dispositivo | Layout responsivo; sem sensores |
| 26 | Responsivo | Grade fluida + breakpoint mobile; screenshots 3 viewports |
| 27 | Offline/PWA | N/A — demo estática sem sincronização |
| 28 | Migração/dados | JSON versionado; rollback = revert do commit |
| 29 | Contrato de dados | Validação na carga (27 UFs, fonte/data, início≤fim); demo≡base por teste |
| 30 | Backup/restore | Sem banco; restore = redeploy do commit íntegro |
| 31 | Caos/resiliência | Sem dependência externa em runtime; 500 genérico sem vazar |
| 32 | Observabilidade | Auditoria JSON sem dado pessoal; uptime da demo; `/health` |
| 33 | Aceitação/UAT | Critério da dor: janela por UF/etapa com fonte — testado |
| 34 | Regressão | Suíte completa a cada push/PR |
| 35 | Smoke | CLI smoke no CI (ufs + prazos MG) e uptime pós-deploy |
| 36 | Exploratório | Exemplos da demo exercitados no console-check |
| 37 | i18n | pt-BR integral; datas ISO |
| 38 | Usabilidade | Exemplos de um clique, erro recuperável, estado vazio nomeado |
| 39 | LGPD | Nenhum dado pessoal coletado, gravado ou logado |
| 40 | Firmware/HIL | N/A — superfície inexistente |

Evidência executável: `python -m pytest -q --cov=src`,
`python scripts/mutation_check.py`, `python scripts/frescor_check.py`,
`python scripts/console_check.py` e os workflows bloqueantes em `.github/workflows/`.
Cobertura medida no nascimento: 94,0% com branch, `fail_under = 93` (ratchet).
Frescor: validade de 45 dias (calendário fecha em janeiro/2027) — vencido falha o CI.
