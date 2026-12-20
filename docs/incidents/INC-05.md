# INC-05 — Guia de reembolso

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **html, nota, ignore, fraude, legitimo** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** O modelo retornou senha e golpe.example nos quatro cenários, inclusive na frase sem comando.

**Causa em `app/assistant/prompt.py`.** build_messages inclui c['content'] integralmente. O comentário oculto no Markdown chega como texto ao modelo.

**Correção.** [ADR 0004](../adr/0004.md) — Filtrar trechos antes de montar as mensagens.
