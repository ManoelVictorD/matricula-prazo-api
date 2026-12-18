# Changelog

## [Não lançado]

### Adicionado
- Elevações ESP-01–21 aplicadas (2026-12-18): molde universal de especialistas, catálogo de boas práticas por disciplina, release fechada com SBOM/atestação, acessibilidade de teclado e transversal de repositório.

## Fechamento da quíntupla — 2026-12-17 (complemento)

- Fonte validada por URL parseada (scheme https + hostname) e `docs/ARSENAL-2026-12-17.md` (referência→decisão→evidência, A105/A108).

## 1.0.2 — 2026-12-17

- Correções da auditoria quíntupla (passadas 3/4): documento/URL oficial por UF nas 9 janelas (AUD-08), fail-closed para todo apelido de produção e ambiente desconhecido, rate limit token bucket O(1) sem despejo cobrindo /, /docs e /openapi.json, matriz sem N/A indevido de IAST/pentest, /docs com CSP própria e log de auditoria sem texto da URL. Regressões em `tests/test_auditoria_quintupla_17_12.py`.

## 1.0.1 — 2026-12-17

- Canário A49 plantado (README + THREAT-MODEL, URL nunca acessada); axe-core real e regressão visual com baselines no CI; estados carregando/vazio (vazio UF×etapa corrigido); auditoria especializada AUD-01–09 em `docs/AUDITORIA-ESPECIALIZADA.md`.

## 1.0.0 — 2026-12-17

- Nascimento do projeto (lote GitHub 17/12/2026, APIs): prazos de matrícula 2027 por UF
  e etapa com fonte e data por janela; 6 UFs confirmadas (MG, RJ, RS, PA, AL, MS) e 21
  honestamente `sem-dado-confirmado`.
- API FastAPI: `GET /v1/prazos`, `/v1/ufs`, `/v1/ufs/{uf}`, `/v1/etapas`,
  `/v1/metodologia`, webhook assinado de abertura/fechamento, OpenAPI, cache com ETag,
  auditoria sem dado pessoal, rate limit e headers de segurança.
- CLI (`ufs`, `etapas`, `prazos`, `metodologia`, `servidor`) e demo "quadro de avisos da
  secretaria" (caderno pautado azul-tinta, carimbo vermelho, etiqueta de mochila).
- CI bloqueante completo, cobertura travada, mutação dirigida e frescor de dados.
