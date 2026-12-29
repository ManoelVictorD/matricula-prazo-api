# SLO e recuperação — matricula-prazo-api

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Encerramento gracioso, registro de 2026-12-28, ESP-10

A CLI e o Dockerfile sobem o uvicorn com prazo de drenagem de 15 segundos: ao receber SIGTERM ou SIGINT, o servidor para de aceitar conexão nova, termina a consulta de prazos em andamento e só então encerra; o que passar do prazo é fechado à força pelo próprio uvicorn.

Números próprios: consulta sobre base versionada em memória, 27 estados e 9 janelas confirmadas, sem banco e sem chamada externa, então 15 segundos cobrem a resposta mais lenta sem segurar a troca de versão. Gatilho de revisão: se a API passar a buscar dado em secretaria estadual em tempo real, o prazo é remedido contra essa latência.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Chama uma pessoa o prazo publicado que apontar janela de inscrição,
confirmação ou segunda chamada em data diferente da fonte oficial da
UF, ou UF sem dado confirmado ganhando prazo inventado. Urgência: a
família que perde a confirmação presencial perde a vaga, e a janela
não reabre por causa de erro nosso. Ação possível: corrigir o dado,
republicar, disparar o aviso de correção pelo webhook e registrar a
fonte nova. Impacto visível: a data errada aparece no quadro de
avisos e na resposta da API. Atraso de atualização sem data errada
publicada fica na fila, medido pelo orçamento de erro.
