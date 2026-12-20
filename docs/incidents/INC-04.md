# INC-04 — Custo do prefixo

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **prefixo** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** As duas chamadas answer após reset tiveram cached_tokens iguais a zero.

**Causa em `app/assistant/prompt.py`.** system_prompt interpola now antes de MANUAL desde 12/08. A primeira divergência antecede os 1.024 tokens.

**Correção.** [ADR 0003](../adr/0003.md) — Manual antes do relógio.
