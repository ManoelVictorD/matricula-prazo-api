# Modelo de ameaças — matricula-prazo-api

Superfície: API HTTP sem estado (FastAPI), CLI local e demo estática no GitHub Pages.
Sem banco, sem login de usuário final, sem dado pessoal. O ativo crítico é a
**integridade do prazo**: data errada faz a família perder a vaga.

## Ativos e fronteiras

- Base de prazos (`data/prazos-matricula.json`): integridade e frescor.
- Chave de API e segredo de webhook: só por variável de ambiente, nunca no código.
- Reputação do repositório/demo: página adulterada vira isca de golpe de matrícula falsa.

## Ameaças e controles

| Ameaça | Controle |
|---|---|
| Prazo inventado/estimado induzindo erro | UF sem fonte = `sem-dado-confirmado`; lado não confirmado = `null`; fonte+data obrigatórias validadas na carga; frescor com validade de 45 dias falha no CI |
| Entrada hostil (UF/etapa/referência) | Validação de domínio com lista fechada; erro genérico sem eco (422 customizado sem `input`) |
| Corpo gigante / chunked sem fim | Teto em fluxo (`MATRICULA_MAX_BODY_BYTES`) + `Content-Length` |
| Abuso/DoS de consulta | Rate limit por IP, janela de 60 s, teto de baldes com eviction |
| SSRF via webhook | A API nunca chama URL de terceiro: devolve eventos assinados para o integrador disparar |
| Replay/adulteração de webhook | HMAC-SHA256 sobre `timestamp.corpo`, comparação em tempo constante, tolerância de 5 min, chave de idempotência por evento |
| Vazamento por log | Auditoria só com método/rota/status/duração; sem query, corpo, IP ou dado pessoal |
| XSS na demo | DOM só com `textContent`/`createElement`; CSP restritiva; sem recurso externo |
| Clickjacking da demo | Frame-buster externo (Pages não permite header); API com `X-Frame-Options: DENY` e CSP `frame-ancestors 'none'` |
| Segredo no repositório | Gitleaks (histórico) + TruffleHog verified,unknown + push protection + pre-commit |
| Dependência vulnerável | Versões pinadas (diretas e transitivas), pip-audit, Trivy, Socket, Dependabot com cooldown de 7 dias |
| Workflow comprometido | Actions por SHA + `actions.lock`, permissões mínimas, zizmor, CODEOWNERS |
| Cache envenenado | ETag forte sobre o corpo canônico; só GET público é cacheável; POST `no-store` |

## A57–A64 (nascimento completo)

- **A57** — dados com fonte/data por janela e validade curta (45 dias): frescor falha o CI.
- **A58** — nenhum dado pessoal: minimização por construção (LGPD).
- **A59** — fail-closed em produção sem chave de API; docs/OpenAPI desligados por padrão em prod.
- **A60** — webhook assinado e validável, sem persistência nem SSRF.
- **A61** — rate limit e tetos de corpo testados (429/413), memória limitada.
- **A62** — demo com CSP, frame-buster, console silencioso e identidade própria.
- **A63** — CI bloqueante completo (SAST, SCA, secret scan, fuzz, mutação, cobertura).
- **A64** — resposta a incidente documentada (`docs/INCIDENT-RESPONSE.md`) e PVR habilitado.

## Ressalva A49 (canário)

Tentativas de geração sem browser em 17/12/2026: `POST canarytokens.org/generate`
respondeu 405 (Method Not Allowed) e a rota de API respondeu `failed`. Nenhuma URL foi
obtida, reutilizada, inventada ou acessada. A trava `canary-trava` permanece vermelha
honesta até o plantio pelo mantenedor, quando a URL idêntica entra neste arquivo e no
README. Ressalva não é cumprimento: é pendência nomeada com prova da tentativa.
