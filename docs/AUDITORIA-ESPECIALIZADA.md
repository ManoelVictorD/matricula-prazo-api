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
