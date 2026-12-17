# Auditoria de nascimento — matricula-prazo-api (17/12/2026)

Vereditos AUD-01–AUD-09 (A98–A106) sobre a árvore publicada; o SHA do HEAD de
publicação está registrado no log do lote e os vereditos valem para esse conteúdo.
Reprova = corrige e re-verifica na mesma passada.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade própria caderno pautado azul-tinta `#1E3A6E` + carimbo `#B3271E` + etiqueta `#F2B705`; distinta do modelo (bordô) e da Armadaine (teste `test_demo_identidade_propria` proíbe as três paletas); layout quadro de avisos com cartões rotacionados, não grade genérica |
| AUD-02 Layout visual | PASSA | Screenshots 390/768/1280 olhados; sobreposição carimbo×sigla encontrada, corrigida (`max-width` na sigla) e re-screenshotada; overflow-x = 0 |
| AUD-03 UX/responsivo | PASSA | Tarefa principal (achar o prazo da UF) em exemplos de um clique + filtros UF/etapa/referência nos 3 viewports; estado vazio e sem-dado nomeados |
| AUD-04 Acessibilidade/performance | PASSA | Axe 4.10.2: 1 violação `region` encontrada (faixa fora de landmark), corrigida e re-rodada com **0 violações**; foco visível, labels ligados, `prefers-reduced-motion`; p95 do motor dentro do orçamento de 500 ms |
| AUD-05 Front-end | PASSA | Console/pageerror zero na interação (console_check + QA); DOM só `textContent`; arquivos de UI 72/74/130 linhas |
| AUD-06 Back-end | PASSA | Validação de domínio no núcleo, 422 sem eco (achado corrigido: o 422 padrão ecoava `input`), rate limit, teto de corpo, auditoria sem dado pessoal — testes adversariais verdes |
| AUD-07 Full-stack | PASSA | Demo consome `demo-data.json` espelhado da base por teste (`demo≡base`); API e CLI sobre o mesmo núcleo; contrato OpenAPI testado |
| AUD-08 Arsenal/referências | PASSA | Referência→decisão: quadro de avisos de secretaria/caderno pautado (identidade atribuída) → cartões pregados + carimbo de status; modelo prático med-prazo-api → estrutura de CI/segurança adaptada sem resíduo (grep limpo); criatividade fora da bolha (educação pública) |
| AUD-09 Cético | PASSA com ressalva nomeada | Tentativa de desprovar: prazo inventado? Não — 21 UFs sem-dado, lados ausentes `null`, fonte/data por janela. Canário A49: **não plantado** (rotas sem browser responderam 405/`failed`), ressalva no README/THREAT-MODEL e trava vermelha honesta — pendência nomeada, não PASSA disfarçado |

Nascimento completo: cobertura 94,0% (branch, `fail_under=93`), mutação dirigida 3/3
(score_break 100), frescor 45 dias com falha no vencimento, snapshot, performance p95,
axe zerado, regressão visual 3 viewports olhada, console silencioso, CODEOWNERS
completo, INCIDENT-RESPONSE, MATRIZ-TESTES 40 camadas, THREAT-MODEL A57–A64.
