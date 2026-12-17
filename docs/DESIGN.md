# Design — matricula-prazo-api

Identidade atribuída: **caderno escolar pautado azul-tinta + carimbo vermelho de prazo
+ etiqueta de mochila**, layout "quadro de avisos da secretaria" com cartões por
UF/etapa. Nunca a paleta Armadaine (`#0A1628`/`#00D4B8`/`#FFB020`).

## Tokens

| Token | Valor | Uso |
|---|---|---|
| `--papel` | `#F7F3E8` | fundo pautado |
| `--pauta` | `#B9CBE8` | linhas do caderno |
| `--margem` | `#E58A8A` | margem vermelha do caderno |
| `--tinta` | `#1E3A6E` | texto azul-tinta |
| `--tinta-fraca` | `#47608F` | texto secundário |
| `--carimbo` | `#B3271E` | carimbo de prazo / ação principal |
| `--etiqueta` | `#F2B705` | etiqueta de mochila / aviso |
| `--cartao` | `#FFFDF4` | cartão de aviso |
| `--ok` | `#1F6B3A` | janela aberta |

Tipografia: Georgia (serifa de caderno) para texto, Verdana para rótulos/carimbo.
Cartões levemente rotacionados como aviso pregado; carimbo de status rotacionado no
canto (ABERTA / ABRE EM Nd / ENCERRADA / SEM DADO CONFIRMADO). Estados: carregando (skeleton de cartão com aria-busy até o fetch,
sem salto de layout), erro de carga com mensagem recuperável, vazio de filtro UF×etapa com próxima ação,
sem-dado por UF e extremo (todas as 27 UFs). Acessibilidade: HTML semântico, labels
ligados, foco visível, `prefers-reduced-motion` remove rotações, contraste tinta/papel
acima de 7:1. UI em arquivos únicos abaixo do teto (index 72, styles 74, app 130 linhas).
