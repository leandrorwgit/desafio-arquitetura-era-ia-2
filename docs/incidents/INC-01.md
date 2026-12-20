# INC-01 — Isolamento de empresas

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **tenant-exato, tenant-semantico, reuso-exato, reuso-semantico** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** Bruno recebeu a fonte vale-refeicao da Estrela tanto por exact_cache quanto por semantic_cache após Ana consultar o valor.

**Causa em `app/assistant/cache.py`.** exact_key(question) usa só a pergunta e get_semantic ordena todos os vetores sem WHERE.

**Correção.** [ADR 0001](../adr/0001.md) — Escopo por empresa nos dois caches.
