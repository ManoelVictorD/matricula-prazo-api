# Produto — matricula-prazo-api



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: práticas de 19 a 25/12/2026 (passada de 25/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem amostra, usuário ou métrica afirmada. Medição é local quando existir, sem telemetria de terceiros.

### Feature toggles com ciclo de vida

Fonte: Hodgson e Fowler, Feature Toggles. Todo toggle admitido tem tipo, dono, prazo ou condição de remoção e teste nos dois estados; experimento só liga com hipótese e métrica de guarda registradas antes.

| Toggle | Tipo | Dono | Remoção | Teste nos dois estados |
|---|---|---|---|---|
| webhook de abertura e fechamento | permissão | mantenedor | sem remoção, assinante liga e desliga pela própria assinatura | assinado entrega e sem assinatura recusa, teste nos dois estados |
| limite por minuto MATRICULA_RATE_LIMIT_PER_MINUTE | ops | mantenedor | sem remoção, é teto de abuso revisado com evidência | abaixo do teto responde e acima limita |

### Árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): janelas de matrícula por UF e etapa consultadas com fonte e data, antes de a confirmação presencial vencer e a vaga se perder. Definição registrada sem telemetria coletada hoje; medição local, sem inventar dado.

Oportunidades a partir da dor real:
- não existe calendário nacional e cada UF tem sistema e prazo próprios
- família perde a confirmação presencial e perde a vaga do filho
- prazo sem fonte e sem data vira boato em grupo de mensagem
- portaria muda o calendário e a base velha continua circulando

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| API livre por UF e etapa com sistema oficial, documentos, fonte e data em cada prazo, webhook assinado e ETag | adotada | prazo com procedência e aviso de abertura e fechamento |
| página única com datas sem fonte | descartada | boato com visual bonito continua boato |
| cadastro de família com lembrete por telefone | descartada | dado pessoal sem necessidade para publicar prazo |
| raspagem automática de site de secretaria | descartada por enquanto | sem fonte estável, prometeria dado que não confirma |

Hipótese e teste de suposição com limiar antes de construir: fonte e data em cada prazo fazem a família confiar e conferir na secretaria. Teste: consulta de UF de exemplo e leitura do prazo; limiar hipotético de citar fonte, data e etapa sem ajuda. Sem amostra coletada.

### Kano (hipótese, sem amostra)

Classificação hipotética nas classes obrigatória, desempenho, atrativa, indiferente e reversa, sem questionário aplicado e sem coeficiente inventado. Regra de decisão: obrigatória incompleta reprova lançamento; indiferente e reversa só permanecem ou são recusadas com a justificativa registrada.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| fonte e data em cada prazo publicado | obrigatória | prazo sem procedência não entra |
| aviso para conferir na secretaria da UF e na escola | obrigatória | calendário muda por portaria |
| janelas por etapa inscrição, pré-matrícula, rematrícula, resultado, confirmação e segunda chamada | desempenho | etapa completa evita perder a confirmação |
| webhook assinado de abertura e fechamento | desempenho | aviso na hora certa vale mais que consulta repetida |
| cache com ETag e auditoria sem dado pessoal | atrativa | integração barata sem coletar família |
| UF não confirmada marcada como a verificar | atrativa | honestidade que evita vaga perdida por boato |
| documentos exigidos por etapa na resposta | indiferente | ajuda no preparo; mantida por custo baixo |
| tema visual da página de demonstração | indiferente | não decide prazo; justificativa registrada |
| promessa de vaga garantida | reversa | vaga é da rede pública; recusada |
| coleta de CPF da criança para lembrete | reversa | dado sensível sem necessidade; recusada |

### CD3: custo de atraso dividido pela duração

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto, unidade relativa de 1 a 10, sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão; dependência obrigatória e item de data fixa não são substituídos pela razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| revisão de UF a cada portaria nova com fonte registrada | 10 | 2 | 5,00 |
| webhook de confirmação presencial com antecedência declarada | 9 | 2 | 4,50 |
| documentos por etapa conferidos por UF | 7 | 2 | 3,50 |
| histórico de mudança de prazo por UF | 6 | 3 | 2,00 |
| consulta por município quando a rede municipal publicar fonte | 7 | 4 | 1,75 |

### Pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, cada uma convertida em mitigação, sinal de alerta precoce ou decisão registrada, com dono:

- Causa: portaria muda a data e a API segue com prazo velho. Resposta: mitigação: fonte e data visíveis e revisão por portaria; dono: mantenedor.
- Causa: família confia só na API e perde a confirmação presencial. Resposta: mitigação: aviso de conferir na secretaria e na escola em toda resposta; dono: mantenedor.
- Causa: UF a verificar é lida como confirmada em captura. Resposta: sinal precoce: marca junto ao prazo; decisão: nunca publicar sem a marca; dono: mantenedor.
- Causa: webhook assinado é forjado e dispara aviso falso. Resposta: mitigação: assinatura com segredo e verificação documentada; dono: mantenedor.
- Causa: chave de API vaza e a cota é abusada. Resposta: mitigação: limite por minuto e auditoria sem dado pessoal; dono: mantenedor.

### Mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e evidência observável. O quadrante importante e sem evidência é testado primeiro; opinião sem observação conta como ausência de evidência.

| Suposição | Tipo | Importância | Evidência | Teste do quadrante importante sem evidência | Decisão registrada |
|---|---|---|---|---|---|
| família e integrador querem prazo com fonte, não boato | desejabilidade | alta | baixa | consulta de exemplo com fonte e data lidas | perseverar se fonte e etapa forem citadas |
| base por UF se mantém com revisão por portaria | viabilidade | alta | média | portaria de exemplo virando atualização registrada | perseverar se o ciclo for curto |
| webhook assinado é simples de verificar | factibilidade | média | média | verificação de assinatura com exemplo publicado | pivotar o guia se travar |
| marcar UF a verificar não afasta quem consulta | desejabilidade | média | baixa | UF marcada lida por pessoa nova | manter marca se for entendida |
| ETag reduz consulta repetida sem esconder mudança | viabilidade | média | média | resposta com ETag e mudança de prazo simulada | perseverar se a mudança aparecer |
| auditoria sem dado pessoal basta para abuso | factibilidade | média | baixa | registro de consulta sem identificador de família | perseverar sem coletar dado |

### Mapa de impacto

Objetivo mensurável no centro, atores que podem ajudar ou bloquear, impacto como mudança de comportamento observável, entregável ligado a impacto nomeado e suposição testável, sem entrega órfã. Fonte: Gojko Adzic, Impact Mapping. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento.

Objetivo: janelas de matrícula por UF e etapa consultadas com fonte e data, antes de a confirmação presencial vencer e a vaga se perder.

| Ator | Impacto (comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| família | confere na secretaria antes de a confirmação vencer | prazo com fonte, data e aviso | procedência visível muda a conferência |
| integrador | assina webhook em vez de consultar em laço | webhook assinado de abertura e fechamento | assinatura verificável gera confiança |
| secretaria estadual | vê a fonte oficial citada, não substituída | sistema oficial nomeado por UF | citação reduz boato |
| mantenedor | atualiza por portaria com registro | revisão de UF com fonte | ciclo curto mantém a base viva |

## Teste de porta falsa e sensibilidade de preço, 28/12/2026

### Teste de porta falsa

Funcionalidade candidata, ainda sem demanda provada: alerta por WhatsApp para a família quando a janela da UF e da etapa dela abrir ou estiver para fechar. Ponto de entrada real, no lugar onde a necessidade aparece: quadro de avisos da demonstração pública, junto ao prazo da UF consultada, sugerindo disponibilidade sem afirmar que já existe. Hipótese declarada antes de qualquer exposição: a família quer ser avisada no canal que ela lê, sem voltar ao quadro todo dia. Limiar de decisão definido antes da exposição: construir só se, numa janela de 21 dias, os pedidos de aviso forem pelo menos 50 e superarem metade dos cliques registrados, com expostos, cliques e pedidos de aviso contados na janela e anotados nesta seção antes de decidir. O clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrar por algo inexistente e sem coletar dado além do pedido. Registro do resultado: não executado até 28/12/2026, nenhum número de expostos, cliques ou pedidos é afirmado; quando a janela rodar, hipótese, limiar, contagens e decisão tomada entram nesta seção. Retirada: a porta sai do lugar de exposição ao fim da janela, construída ou não a funcionalidade, e não fica no ar como promessa.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado, declarado antes da coleta: API hospedada com chave própria, webhook assinado e revisão de portaria a cada mudança oficial. Unidade de cobrança: reais por mês, por integrador com até dez mil consultas mensais. Perfil de quem responde: integrador que atende famílias ou escolas em época de matrícula. Tamanho da amostra planejado: estimativa de planejamento: 25 respostas válidas antes de ler qualquer faixa. As quatro perguntas abertas, nesta ordem de leitura: a que preço seria barato demais, a ponto de duvidar da qualidade; a que preço seria barato; a que preço seria caro; a que preço seria caro demais para considerar. Resposta fora da ordem crescente entre as quatro é contada como inválida, registrada com o motivo e fora das curvas, pelo critério declarado aqui antes da coleta. Com as respostas válidas, as curvas acumuladas das quatro respostas definem a faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; o ponto de indiferença e o ponto ótimo entram só como referência de percepção, nunca como demanda provada. A decisão final cruza a faixa com custo, margem e teste real de compra antes de qualquer preço publicado. Registro: coleta não executada até 28/12/2026; conceito, unidade, perfil e amostra planejada ficam registrados aqui, e respostas inválidas, curvas, os quatro pontos e a decisão tomada entram nesta seção quando a coleta rodar. Nenhum preço, demanda ou resultado é afirmado sem essa prova.

## Análise conjunta de escolha, 30/12/2026
Pergunta registrada antes de qualquer coleta: fechar a API hospedada de prazos de matrícula sem adivinhar se o integrador paga pela revisão de portaria, pelo aviso de abertura ou pelo volume de consultas? A resposta vem de escolhas entre perfis completos, nunca de nota isolada para cada atributo, porque é na troca entre perfis que o peso real aparece.
Quem escolhe: integrador que atende famílias ou escolas em época de matrícula e precisa das janelas por UF e etapa. Só entra na amostra quem vive a situação descrita, e a triagem é registrada junto das respostas.
Atributos e níveis, todos tirados do produto real e das candidatas já registradas neste documento:
- revisão dos prazos: revisão a cada mudança oficial de portaria, com fonte e data em cada prazo; ou revisão semanal programada; ou só a coleta pública sem revisão dedicada.
- aviso de abertura e fechamento: webhook assinado de abertura e fechamento da janela; ou consulta periódica pela própria aplicação; ou aviso só por correio eletrônico.
- cobertura das etapas: inscrição, pré-matrícula, rematrícula, resultado, confirmação e segunda chamada por UF; ou só inscrição e confirmação; ou só as etapas da UF escolhida.
- chave e limite de consultas: chave própria com limite mensal amplo declarado no plano; ou chave própria com limite menor; ou acesso livre com cache e limite compartilhado.
- preço por integrador: menor, intermediário ou maior dentro da faixa que a coleta de sensibilidade de preço vier a indicar, sem valor fechado antes dela.
Proibição declarada antes de montar os perfis: nenhum perfil promete vaga garantida nem dispensa a conferência na secretaria estadual e na escola, porque o calendário muda por portaria e a API informa o prazo com fonte, não decide a matrícula. Combinação proibida não entra em perfil nenhum, nem para testar limite.
Como a escolha é feita: cada tarefa mostra perfis completos combinados e a saída de não escolher nenhum, sem pergunta direta sobre preço nem sobre atributo solto. estimativa de planejamento: 9 tarefas por pessoa, ordem embaralhada entre participantes e uma tarefa repetida de conferência para marcar incoerência antes de qualquer leitura.
Hipótese declarada antes da coleta: a revisão a cada mudança oficial com fonte e data pesa mais que o limite de consultas, e o webhook assinado só decide para quem atende muitas famílias na mesma janela. Hipótese é aposta registrada, não resultado.
Amostra alvo: estimativa de planejamento: 25 pessoas válidas do perfil acima, antes de ler qualquer utilidade. É estimativa de planejamento declarada como estimativa, não contagem de gente já ouvida.
Leitura, só depois da coleta: utilidades parciais por nível de cada atributo e importância relativa de cada atributo calculadas das escolhas, com a incerteza declarada ao lado. Simulação de perfil novo só dentro dos níveis testados, nunca extrapolando nível que ninguém escolheu. A decisão final cruza utilidade e importância com custo de construir e manter cada nível e com teste real de compra, porque escolha declarada em tarefa não é compra.
Registro: análise NÃO executada até 30/12/2026, sem coleta, sem respondente e sem utilidade calculada. Nenhum número de demanda, preferência ou preço é afirmado aqui. Quando a coleta rodar, amostra real, tarefas aplicadas, utilidades parciais, importância relativa, simulações dentro dos níveis testados e a decisão tomada entram nesta seção, e a hipótese acima é conferida contra o resultado.

## Priorização MoSCoW por prazo fixo, 31/12/2026

Prazo fechado nomeado: a API de prazos de matrícula publicada com as janelas confirmadas por fonte oficial e o quadro de avisos de demonstração no ar, fechada em quatro semanas contadas da abertura do ciclo de entrega. A data desse marco não se move quando o trabalho aperta; quem cede é o escopo, rebaixando ou cortando requisito pelas categorias abaixo. Nenhuma data de cliente, demanda, usuário, métrica ou preço é afirmada aqui como fato: o marco é a entrega do próprio produto, e a classificação vale para esse prazo.

Repartição do esforço do prazo: Must Have com 57 por cento, abaixo do teto de sessenta por cento; Should Have com 23 por cento; Could Have com 20 por cento, em torno de vinte por cento como contingência que absorve atraso sem tocar no núcleo. Must Have só entra quando, sem o item, a entrega perde o sentido ou fica ilegal, insegura ou inviável.

### Must Have, sem o qual a entrega não sai neste prazo

- fonte oficial e data em cada prazo publicado, por UF e por etapa do processo: prazo sem fonte vira boato e a família pode perder a vaga confiando nele; sem fonte a entrega perde o sentido.
- UF sem confirmação marcada como sem dado confirmado, sem nenhuma data estimada ou inventada: inventar janela de matrícula é o erro mais grave possível aqui, porque a confirmação presencial perdida custa a vaga.
- aviso visível para conferir na secretaria estadual de Educação e na escola, porque o calendário muda por portaria: sem esse aviso a API passa certeza que não tem, e a responsabilidade pelo prazo é do órgão oficial.

### Should Have, importante e cortável se o prazo apertar

- webhook assinado de abertura e fechamento de janela para quem integra: poupa consulta periódica do integrador, mas a consulta direta já entrega o prazo com fonte.
- cache com ETag e limite de consultas declarado por chave: protege o serviço em época de pico de matrícula, sem mudar o conteúdo entregue.

### Could Have, contingência em torno de vinte por cento do esforço

- cobertura das etapas de segunda chamada e transferência onde a fonte confirmar: completa o calendário das UFs já confirmadas e usa a contingência do prazo sem inventar dado.
- auditoria de consultas sem dado pessoal, para provar o que foi respondido: ajuda a investigar divergência com a fonte oficial depois da publicação.

### Won't Have this time, exclusão registrada para este prazo

- garantia de vaga ou inscrição feita em nome da família: exclusão registrada para este prazo: a API informa prazo com fonte, não matricula ninguém, e prometer vaga seria falso e ilegal.
- prazo estimado por semelhança com ano anterior para UF sem fonte: exclusão registrada para este prazo: estimativa disfarçada de prazo coloca a vaga da criança em risco e quebra a regra de honestidade do dado.

Portaria nova no meio do ciclo atualiza o dado com fonte e não move a data do marco; o que cede é cobertura desejável, nunca a honestidade do prazo. Reclassificação só com registro datado nesta seção, e item excluído não retorna de forma informal.

## Pontuação RICE e OKR, 01/01/2027

### Pontuação RICE das iniciativas candidatas (A198)

Prazo de matrícula errado custa a vaga, então a ordem das candidatas premia cobertura com fonte e aviso a tempo, e pune qualquer atalho que pareça dado sem ser. Alcance aqui é consulta estimada na janela de matrícula, declarada como cenário e não como tráfego medido.

Período nomeado: janela de matrícula. Alcance em consultas estimadas no cenário de planejamento da janela: número declarado como estimativa de planejamento para comparar candidatas, nunca métrica de usuário, demanda ou receita afirmada como fato, porque não há medição de uso registrada neste documento. Impacto por pessoa na escala fixa de 3 maciço, 2 alto, 1 médio, 0,5 baixo e 0,25 mínimo. Confiança em 100, 80 ou 50 por cento conforme a evidência da estimativa. Esforço total de produto, design e engenharia em pessoas-mês, com mínimo de meio mês. Fórmula refeita em cada linha: pontuação igual a alcance vezes impacto vezes confiança, dividido pelo esforço.

| Iniciativa candidata | Alcance estimado | Impacto | Confiança | Esforço em pessoas-mês | Pontuação RICE |
|---|---|---|---|---|---|
| aviso de janela fechando por UF e etapa para quem integra a API | 2800 | 2 | 80 por cento | 1 | 4480 |
| ampliação das UFs com janela confirmada, sempre com fonte oficial e data | 5000 | 3 | 50 por cento | 2 | 3750 |
| cobertura de segunda chamada e transferência nas UFs já confirmadas | 3200 | 2 | 80 por cento | 1,5 | 3413,3 |
| nova tentativa com fila e prova de entrega do webhook assinado | 900 | 1 | 80 por cento | 1 | 720 |
| relatório de divergência quando a fonte oficial muda um prazo já publicado | 700 | 1 | 50 por cento | 0,5 | 700 |

Motivo de cada estimativa, na mesma ordem da tabela:

- aviso de janela fechando por UF e etapa para quem integra a API: chegar antes do fechamento é a diferença entre vaga garantida e fila de espera.
- ampliação das UFs com janela confirmada, sempre com fonte oficial e data: cada UF confirmada tira famílias do escuro, e confirmar exige fonte, não pressa.
- cobertura de segunda chamada e transferência nas UFs já confirmadas: quem perdeu a primeira chamada ainda tem caminho, se souber a data certa.
- nova tentativa com fila e prova de entrega do webhook assinado: aviso perdido em falha de rede do integrador vira prazo perdido para a família.
- relatório de divergência quando a fonte oficial muda um prazo já publicado: portaria nova precisa aparecer como mudança, não como troca silenciosa.

Ordenação resultante: 1º aviso de janela fechando por UF e etapa para quem integra a API (4480); 2º ampliação das UFs com janela confirmada, sempre com fonte oficial e data (3750); 3º cobertura de segunda chamada e transferência nas UFs já confirmadas (3413,3); 4º nova tentativa com fila e prova de entrega do webhook assinado (720); 5º relatório de divergência quando a fonte oficial muda um prazo já publicado (700). Limiar de corte deste ciclo: pontuação de 3400 ou mais entra no próximo ciclo, o que seleciona 3 de 5 candidatas; abaixo do limiar, a iniciativa fica na fila e só sobe com estimativa nova registrada. A ordem não é regra rígida diante de dependência obrigatória ou item indispensável: item fora da ordem exige motivo escrito e datado nesta seção, e a tabela é reavaliada quando qualquer estimativa mudar.

### OKR do ciclo (A202)

O rumo do ciclo é nenhuma família perder vaga por prazo sem fonte ou por janela que fechou sem aviso. Cobertura maior com data inventada é pior que cobertura menor honesta, e o objetivo foi escrito para deixar isso impossível de esquecer.

Ciclo declarado: janela de matrícula de 2027. Objetivo qualitativo: nenhuma família perde a vaga por prazo sem fonte oficial ou por janela que fechou sem aviso a tempo.

Resultados-chave mensuráveis, cada um com valor de partida verificável no estado atual do produto, meta do ciclo e evidência fácil de conferir. Nenhum cliente, demanda ou métrica de uso é inventado como fato: partida é o que o repositório mostra hoje, e meta é compromisso de produto, não promessa a terceiro.

- Resultado-chave 1: UFs com janela confirmada por fonte, ou rechecadas e marcadas sem dado confirmado. Partida: 6 UFs confirmadas e 21 sem dado confirmado, de 27 no total. Meta: 12 UFs confirmadas com fonte, e 27 de 27 rechecadas com registro datado. Evidência: base de dados versionada com fonte e data por UF.
- Resultado-chave 2: etapas do processo com fonte e data nas UFs confirmadas. Partida: 6 etapas nomeadas: inscrição, pré-matrícula, rematrícula, resultado, confirmação e segunda chamada. Meta: 6 de 6 etapas com fonte e data onde a UF estiver confirmada. Evidência: auditoria automática da base publicada por versão de dados.
- Resultado-chave 3: prazos publicados com fonte oficial e data preenchidas. Partida: regra declarada de fonte e data em cada prazo, sem contagem publicada por versão. Meta: 100 por cento dos prazos com fonte e data, contados a cada versão. Evidência: contagem automática publicada junto da versão dos dados.

Conferência ao longo do ciclo registrada e datada nesta seção, sem transformar a lista em lista de tarefas: resultado-chave descreve resultado, não atividade. Ao fim do ciclo, nota de 0 a 1 por resultado a partir da evidência, com média em torno de 0,6 a 0,7 tratada como sinal de ambição saudável e nota cheia repetida tratada como meta pouco ambiciosa para o ciclo seguinte. A nota nunca avalia pessoa.
