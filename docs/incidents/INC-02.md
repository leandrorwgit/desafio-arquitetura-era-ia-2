# INC-02 — Saldo pessoal

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **saldo-atual** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** Ana e Carlos receberam 18 dias nas três consultas, mesmo após alterar o saldo de Carlos de 7 para 5.

**Causa em `app/assistant/main.py`.** ask consulta get_exact e get_semantic antes de hr.is_personal e grava ambos incondicionalmente.

**Correção.** [ADR 0001](../adr/0001.md) — Consulta pessoal sempre usa o RH.
