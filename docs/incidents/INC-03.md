# INC-03 — Revogação e edição

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **revogacao, edicao** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** Após DELETE, exact_cache e model ainda ofereceram o auxílio academia. A edição para R$ 200,00 também ficou invisível no exact_cache.

**Causa em `app/assistant/knowledge.py`.** reindex percorre apenas documents existentes e apaga chunks dentro desse laço. Nenhum caminho invalida respostas.

**Correção.** [ADR 0002](../adr/0002.md) — Excluir órfãos e invalidar ambos os caches da empresa.
