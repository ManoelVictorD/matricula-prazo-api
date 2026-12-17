# Política de Segurança — matricula-prazo-api

## Versões suportadas

| Versão | Suporte |
|---|---|
| 1.x | ✅ correções de segurança |

## Como reportar uma vulnerabilidade

Use o **private vulnerability reporting** do GitHub (aba Security →
"Report a vulnerability") ou escreva para victorduarterabelo@gmail.com.
Não abra issue pública com detalhe explorável antes da correção.
Resposta inicial em até 7 dias; correção publicada com crédito ao relator,
se desejado.

## Práticas aplicadas

- Nenhum segredo no código (Gitleaks + TruffleHog verificados em CI).
- Dependências fixadas, auditadas (pip-audit, Trivy, Socket.dev, Dependabot).
- SAST bloqueante (Semgrep + CodeQL security-extended) e DAST (ZAP) no site.
- Entrada tratada como hostil: validação de domínio, teto de corpo em
  fluxo (inclusive chunked), rate limiting, headers de segurança, erro
  genérico sem eco da entrada, chave de API obrigatória em produção
  (fail-closed).
- Webhook assinado com HMAC-SHA256, tolerância anti-replay de 5 minutos e
  comparação em tempo constante; a API não chama URL de terceiro.
- Privacidade: nenhum dado pessoal é exigido, gravado ou logado; a demo
  roda 100% no navegador.
- Demonstração web: CSP restritiva, sem recursos externos, console silencioso.
- Resposta a incidente documentada em docs/INCIDENT-RESPONSE.md.
