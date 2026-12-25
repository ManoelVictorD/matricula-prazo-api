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
