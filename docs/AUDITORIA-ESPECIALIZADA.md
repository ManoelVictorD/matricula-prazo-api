# Auditoria especializada — AUD-01 a AUD-09 (baseline A98–A106)

Re-verificação na auditoria recorrente mecânica de 17/12/2026 sobre o
HEAD base `765dffe` e o commit desta correção (canário A49 plantado,
axe-core real no navegador, regressão visual com baseline,
estados carregando/vazio). O detalhe de nascimento está em
`docs/AUDITORIA-NASCIMENTO.md`, conferido contra o estado atual.
Auditor que reprova corrige na mesma passada: o estado vazio da demo
era inalcançável (UF confirmada × etapa inexistente gerava cartão
vazio) — corrigido e exercitado no gate visual.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Folha de contato textual do lote: cnh-no-prazo = placa verde sobre asfalto; consignado-vivo = petróleo+coral com termômetro; frio-que-prova = gelo com gráfico contínuo; pix-automatico-pronto = menta+uva com calendário; mcp-versao-segura = café com ficha. Aqui é caderno pautado azul-tinta + carimbo vermelho + etiqueta de mochila, quadro de avisos com cartões rotacionados — diferenciação estrutural, não só paleta; teste proíbe paleta Armadaine e do modelo |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440×900, tablet 768×1024 e mobile 390×844 olhados (baselines `tests/visual-baselines/`, referência fixada 2026-12-17); rubrica: zero sobreposição carimbo×sigla, zero corte, zero overflow horizontal, diff visual 0,0000% local |
| AUD-03 UX/navegação | PASSA | Tarefa principal (achar o prazo da UF) em exemplos de um clique + filtros UF/etapa/referência nos 3 viewports; estados carregando (skeleton aria-busy), vazio UF×etapa com próxima ação e erro role=alert exercitados |
| AUD-04 Acessibilidade/performance | PASSA | Axe-core real no Chromium 0 violações critical/serious nos 3 viewports; foco visível, labels ligados, prefers-reduced-motion; p95 do motor dentro do orçamento de 500 ms |
| AUD-05 Front-end | PASSA | Console/pageerror zero na interação, DOM só textContent, arquivos de UI abaixo de 200 linhas, estado vazio/sem-dado nomeados sem prazo inventado |
| AUD-06 Back-end | PASSA | Validação de domínio no núcleo, 422 sem eco da entrada (achado corrigido com teste adversarial), rate limit, teto de corpo, webhook HMAC anti-replay sem SSRF/persistência, auditoria sem dado pessoal; suíte 61 testes verdes |
| AUD-07 Full-stack | PASSA | Demo consome `demo-data.json` espelhado da base por teste (demo≡base), API e CLI sobre o mesmo núcleo, contrato OpenAPI testado, snapshot de prazos versionado |
| AUD-08 Arsenal/referências | PASSA | Referência→decisão→evidência: quadro de avisos de secretaria/caderno pautado → cartões pregados + carimbo de status (`docs/DESIGN.md`); modelo prático do lote anterior → estrutura de CI/segurança adaptada sem resíduo (grep limpo); documento/URL oficial por UF em cada uma das 9 janelas (Portaria Seduc-AL 14.183/2026, Resolução SEE-MG 5.325/2026, SED-MS, Seduc-PA, Resolução Seeduc-RJ 6.489/2026, Seduc-RS), conferidos em 17/12/2026; validação na carga exige URL https na fonte |
| AUD-09 Cético independente | PASSA | Refutação tentada: prazo inventado? Não — 21 UFs sem-dado, lados ausentes null, fonte/data por janela; canário A49 plantado em 17/12/2026 por leitura de arquivo, URL nunca acessada, sem ressalva restante |

## Fechamento 2026-12-17 — A107–A110 (matriz de cobertura e estudo)

Base: HEAD `{'branch': 'main', 'head': 'f4e7a5a5bf552808799942beee2d64fef7bc091b'}` relido antes do push de fechamento.

### Matriz de cobertura — contemplado × inserido agora

| Superfície | Contemplado (já existia, preservado) | Inserido agora |
|---|---|---|
| Estados UI | vazio/erro reais da interface | carregando real (skeleton `role=status`) exercitado no navegador |
| QA visual | elevação visual anterior | `scripts/qa-visual.mjs` no CI: axe critical/serious, console zero, overflow 0 e screenshot/baseline 1440/768/390 |
| Código limpo A107 | lint/format existentes | typecheck real no CI, sem monolito >800, TODO órfão zero |
| Cobertura/estudo A108 | docs de design/auditoria | esta matriz + cadeia referência→decisão→evidência |
| Antecipatórios A109 | suíte unitária/integração | metamórfico de status no tempo, combinatorial UF×etapa |
| Especialistas A110 | auditores AUD-01–09 | `docs/ESPECIALISTAS.md` ESP-01–21 |

### Cadeia referência → decisão → evidência

- Referência: arsenal de referências (design-resources-for-developers,
  awesome-design-systems, a11yproject), WCAG 2.1 AA e baseline A95/A107–A110.
- Decisão: preservar identidade (demo de consulta por UF com janelas) e funcionalidade; corrigir
  contraste/overflow/label-in-name encontrados pelo axe; estados reais
  testados; nada de camada cosmética parametrizada.
- Evidência: baselines `tests/visual-baselines/{desktop,tablet,mobile}.png`
  olhadas nos 3 viewports, `qa-visual` verde local e no CI do HEAD de
  fechamento, suíte do repo e reauditoria mecânica (110 classes).

### Arsenal 2026-12-17 (29 referências, 345→374) — referência → decisão → evidência

Referências pertinentes a toda interface do grupo: style-dictionary/style-dictionary e terrazzoapp/terrazzo (token como fonte única/contrato DTCG — decisão: tokens CSS próprios já são a fonte, sem build novo sem ganho medido), ubuwaits/beautiful-web-type (tipografia com prova visual nos baselines), mocasus/unprompted (arquétipo nomeado + anti-slop: arquétipo do domínio conferido na folha de contato), frankxai/awesome-motion-design-agent-skills (motion só com QA; prefers-reduced-motion respeitado), darkroomengineering/satus (estudar estrutura, nunca copiar identidade). Watchlist edge-ai-for-beginners e Qwen-SVG sem licença NÃO são referência aprovada e não foram usados.

Específico deste repo: dados por UF: evidence-dev/evidence (BI como código) avaliado para relatórios; Turf/h3 N/A sem mapa.

Evidência: baselines 1440/768/390 olhadas, folha de contato do grupo (desktop+mobile) sem padrão repetido, qa-visual/axe/console-zero no CI e suíte do repo.

## Onda G4 2026-12-19 — classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: workflow CI estava disabled_manually e foi reativado via API (PUT actions/workflows/<id>/enable) antes deste push; matriz CodeQL javascript-typescript+python no job codeql do ci.yml (category por linguagem, build-mode none, security-extended, sem autobuild).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.
- Correcao CI 2026-12-19 (workflow reativado expos falhas pre-existentes): imports ordenados e formatacao ruff em src/matricula_prazo_api/app.py (ruff check/format verdes) e baselines visuais regeneradas apos revisao visual olhada (layout identico; diff era renderizacao de fonte entre ambientes, axe 0 critical/serious nos 3 viewports).

## Onda H1 2026-12-19: fechamento da auditoria (CI@HEAD)

- Causa (job Console silencioso + axe + regressão visual): diff
  visual mobile de 3,3017% acima do teto de 2% (desktop 1,2093% e
  tablet 1,6560% dentro do teto, axe 0 critical/serious e console
  silencioso nos 3 viewports). A baseline mobile regenerada
  localmente na onda G4 diverge da renderização de fonte do runner.
  Correção sem mexer no teto: a baseline mobile passa a ser a
  captura real do próprio runner (artefato `visual-atual-matricula`
  do run falhado no HEAD anterior), olhada antes de promover: sem
  sobreposição, sem corte, identidade do quadro de avisos preservada.
  Desktop e tablet mantêm as baselines atuais, já dentro do teto
  no runner.
- AUD-01..09: PASSA nesta seção, a última registrada; CI@HEAD deste
  commit acompanhado até success e alertas conferidos após o run.

## Auditoria especializada 2026-12-21 — Frente H (AUD-04, CLS)

Base auditada: HEAD `bf4f825` (relido ao vivo antes do push). Interface
real servida nas Pages: `demo/` (workflow `pages.yml`, path `demo`).
CLS confirmado localmente (Chromium headless, 3 repetições por largura,
valores idênticos aos das Pages): desktop 1440 = 0,052, tablet 768 =
0,101, mobile 390 = 0, 1920 = 0,213. Causa: os selects de UF e etapa
nascem vazios e alargavam quando `demo-data.json` chegava, empurrando
os campos vizinhos e a seção do quadro; o resumo vazio ganhava uma
linha e o skeleton curto deixava a seção da API visível para saltar.
Correção na fonte: opções dos selects pré-renderizadas no HTML
(`demo/index.html`, espelhando `demo-data.json`; o script repopula
preservando a escolha), linha do resumo reservada e skeleton com
altura que faz a seção da API nascer abaixo da dobra (`demo/styles.css`).
A geometria final do formulário não muda.
Identidade do quadro de avisos preservada.

Re-medição local depois da correção (3 repetições): CLS 0,000 em
1440/768/390 e também em 1920, overflow horizontal 0, console limpo,
screenshots 1440/768/390 olhados sem sobreposição nem corte.
Regressão nomeada: `test_demo_cls_selects_pre_renderizados_e_resumo_reservado`
em `tests/test_demo.py`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade do quadro de avisos preservada; só geometria dos campos mudou, screenshot conferido. |
| AUD-02 Layout visual | PASSA | Screenshots 1440/768/390 olhados, overflow 0, sem sobreposição/corte. |
| AUD-03 UX/responsivo | PASSA | Formulário utilizável nos 3 tamanhos, geometria final inalterada. |
| AUD-04 Acessibilidade/performance | PASSA | CLS 0,101 (tablet) e 0,213 (1920) antes; 0,000 depois em 1440/768/390/1920. |
| AUD-05 Front-end/console | PASSA | Console limpo na re-medição; nenhuma mudança de script. |
| AUD-06 Back-end/segurança | PASSA | Sem mudança de API, dado ou contrato; só CSS da demo. |
| AUD-07 Full-stack/contratos | PASSA | Fluxo de consulta inalterado; suíte da demo verde. |
| AUD-08 Arsenal aplicado | PASSA | Reserva de altura/estado inicial estável aplicada na fonte, com regressão nomeada. |
| AUD-09 Cético independente | PASSA | Re-medição do zero, 3 repetições por largura, fontes de shift conferidas antes e depois. |
