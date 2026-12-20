# INC-06 — Dados nos traces

Na versão original (tag v1-baseline), execute na raiz em ambiente descartável. O comando reproduz a sequência completa, inclusive a preparação dos caches. Confira as linhas **privacidade** no terminal e em `evals/report.json`.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

**Observação.** A busca no Jaeger encontrou dados pessoais em produção após perguntas de saldo.

**Causa em `app/assistant/main.py`.** ask registra messages[1] em app.prompt, incluindo CPF e salário de employee_block, e telemetry.setup exporta direto ao Jaeger.

**Correção.** [ADR 0005](../adr/0005.md) — Captura por ambiente e redação no Collector.

Na main, o item adicional etapas verifica a instrumentação do trace.
