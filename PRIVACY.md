# Privacidade — matricula-prazo-api

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Encarregado pelo tratamento, artigo 41 da LGPD, registro de 2026-12-28

O fluxo real desta API é consulta a prazo público de matrícula por estado e etapa: a requisição traz sigla de estado, etapa e data de referência opcional, sem nome de criança, sem documento e sem conta. A resposta devolve janela, sistema oficial e fonte. A demonstração roda no navegador e não envia consulta a servidor do projeto.

Encarregado indicado para este repositório: o mantenedor do projeto, conta ManoelVictorD no GitHub, no papel de canal de comunicação com titulares e com a ANPD para este produto. Canal real já existente: issue pelos templates do repositório, conforme o SUPPORT.md, sem dado pessoal de família ou de aluno. Falha de segurança segue o canal privado do SECURITY.md.

Quem hospeda a API e registrar dado pessoal no próprio ambiente responde por esse registro; este código não cria essa cópia.
