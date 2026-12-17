# Resposta a incidente — matricula-prazo-api

## 1. Quem age
O mantenedor (Manoel Victor Duarte). Reportes chegam pelo reporte
privado de vulnerabilidades do GitHub (PVR) ou pelo e-mail do
[SECURITY.md](../SECURITY.md). Alerta automático: workflow de uptime
horário abre issue quando a demo sai do ar.

## 2. Conter (nesta ordem)
1. **Site/demo adulterado ou suspeito** — despublicar o GitHub Pages
   (ou reverter para o último commit íntegro conhecido) antes de
   investigar: página adulterada vira isca de golpe de matrícula falsa.
2. **Segredo vazado** — revogar/rotacionar `MATRICULA_API_KEY` e
   `MATRICULA_WEBHOOK_SECRET` primeiro; apagar do histórico depois. Assinatura
   antiga deixa de validar na hora da rotação.
3. **Dependência comprometida** — fixar na última versão boa conhecida,
   rebuildar, republicar e conferir o SBOM contra a lista de versões
   maliciosas.
4. **Conta do mantenedor** — revogar sessões e tokens, trocar
   credenciais, revisar pushes e workflows recentes.
5. **Prazo errado induzindo perda da vaga** — corrigir
   `data/prazos-matricula.json`, subir a versão dos dados, registrar no
   CHANGELOG e republicar demo + API na mesma passada.

## 3. Prazos
- Falha crítica explorável: contenção imediata, correção em até 7 dias.
- Demais falhas: próximo ciclo de manutenção, registrado no changelog.
- Resposta inicial a reporte: até 7 dias (SECURITY.md).

## 4. Comunicar
Sem usuários cadastrados, a comunicação é o próprio repositório:
changelog, nota no README quando o impacto for visível e crédito ao
relator, se desejado.

## 5. Registrar (post-mortem)
O que aconteceu, como entrou, o que foi contido, o que muda no
processo (baseline/checklist/CI) para não repetir — registrado no
repositório, com teste de regressão para o achado (A69).
