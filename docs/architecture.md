# Arquitetura — matricula-prazo-api

```
data/prazos-matricula.json   base versionada (27 UFs, fonte/data por janela)
src/matricula_prazo_api/
  core/dados.py              carga + validação da base (cache em memória)
  core/matricula.py          motor: status/urgência por janela, filtros, metodologia
  core/webhook.py            eventos abre/fecha, assinatura HMAC, validação anti-replay
  app.py                     HTTP: rotas, rate limit, cache ETag, auditoria, headers
  cli.py                     CLI sobre o mesmo núcleo
  config.py                  ambiente (fail-closed em prod)
demo/                        quadro de avisos estático (demo-data.json espelha a base)
```

Decisões: sem banco e sem estado (escala horizontal trivial, nada para vazar); dado
público de calendário é cacheável com ETag forte; webhook nunca chama terceiro (sem
SSRF) — o integrador agenda e dispara; lado de janela que a fonte não confirma é
`null`, nunca estimado; UF sem fonte é `sem-dado-confirmado`, nunca prazo inventado.
