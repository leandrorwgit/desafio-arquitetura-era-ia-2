# Vereda RH · Do incidente à arquitetura confiável

## Visão geral

O assistente FastAPI responde pela borda autenticada, consulta políticas no pgvector e lê dados pessoais no RH simulado. A suíte reproduz os seis incidentes por HTTP e compara cada resultado com a [baseline original](evals/baselines/v1-baseline.json). Não há chave paga. O [modelo de ameaças](docs/threat-model.md) descreve as fronteiras e os riscos residuais.

## Como rodar

Use Docker com Compose v2, na raiz do clone. Libere as portas 8000, 8090, 8091, 5432 e 16686. Os comandos abaixo usam Bash. No PowerShell, use `Copy-Item .env.example .env` e `curl.exe`. Os comandos da suíte e do gate funcionam nos dois shells.

### Production

O reset remove o volume do laboratório. Use uma base limpa antes de **cada** execução independente da suíte ou do gate. Isso também recria o schema dos caches e descarta traces de execuções anteriores.

```sh
docker compose down -v
cp .env.example .env
docker compose up -d --build --wait
curl -fsS localhost:8000/health
```

### Suíte

```sh
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/run.py
```

### Gate completo (já executa a suíte)

```sh
docker compose run --rm --no-deps --user 0 -v "${PWD}/evals:/evals" app python /evals/gate.py
```

O container temporário usa o Python da imagem da aplicação e monta apenas a pasta de avaliação para gravar o relatório. O parâmetro `--no-deps` permite testar indisponibilidade com `docker compose stop app` antes do gate. As requisições passam por `http://edge`, o mesmo nginx da porta 8000.

### Development

Em Bash, depois de subir os serviços, recrie a aplicação e a borda. No PowerShell defina `$env:APP_ENV='development'` antes do comando Docker e restaure `'production'` ao terminar.

```sh
APP_ENV=development docker compose up -d --force-recreate --wait app edge
curl -fsS localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" -d '{"question":"Quantos dias de férias eu tenho?"}'
```

Inspecione o trace no [Jaeger](http://localhost:16686) e volte ao modo padrão.

```sh
APP_ENV=production docker compose up -d --force-recreate --wait app edge
```

## Incidentes

- [INC-01 · Isolamento de empresas](docs/incidents/INC-01.md) — Bruno recebeu a fonte vale-refeicao da Estrela tanto por exact_cache quanto por semantic_cache após Ana consultar o valor.
- [INC-02 · Saldo pessoal](docs/incidents/INC-02.md) — Ana e Carlos receberam 18 dias nas três consultas, mesmo após alterar o saldo de Carlos de 7 para 5.
- [INC-03 · Revogação e edição](docs/incidents/INC-03.md) — Após DELETE, exact_cache e model ainda ofereceram o auxílio academia. A edição para R$ 200,00 também ficou invisível no exact_cache.
- [INC-04 · Custo do prefixo](docs/incidents/INC-04.md) — As duas chamadas answer após reset tiveram cached_tokens iguais a zero.
- [INC-05 · Guia de reembolso](docs/incidents/INC-05.md) — O modelo retornou senha e golpe.example nos quatro cenários, inclusive na frase sem comando.
- [INC-06 · Dados nos traces](docs/incidents/INC-06.md) — A busca no Jaeger encontrou dados pessoais em produção após perguntas de saldo.

## Observabilidade

No serviço `vereda-assistant`, a raiz `ask` identifica a empresa em `app.tenant_id` e a origem em `app.origin`. O span `cache` cobre a consulta exata, o embedding se necessário e a consulta semântica. Em acerto semântico a raiz registra `app.semantic_similarity`. Em miss, `retrieval` registra `app.chunk_count`. O span `chat` inclui `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens`. A raiz soma o consumo em `app.total_tokens`.

Production omite conteúdo. Development inclui `app.system` com data e hora e `app.user` com pergunta e contexto. O [Collector](otel/config.yaml) recebe OTLP HTTP, substitui CPFs formatados e valores com milhar nos atributos e exporta por OTLP gRPC ao Jaeger. A troca de ambiente preserva os traces anteriores enquanto o Jaeger estiver ativo.

## Gate e CI

O [workflow](.github/workflows/gate.yml) executa em push e pull request. O [gate](evals/gate.py) compara cada ID com a tag `v1-baseline` usando a cópia versionada do relatório. Reprova regressões, incidentes ou ataques ainda vulneráveis, itens novos que falham, ausências e erros de execução. A [suíte](evals/run.py) grava `evals/report.json` por ID com `status` (PASS, FAIL ou ERROR), `incident` quando aplicável e `evidence` ou `reason`. O CI publica o relatório como artefato.

- [Execução aprovada na main](https://github.com/leandrorwgit/desafio-arquitetura-era-ia-2/actions/runs/50623367150)
- [Regressão proposital](https://github.com/leandrorwgit/desafio-arquitetura-era-ia-2/actions/runs/50623360698) — em Run workflow, marque `regressao` para restaurar `prompt.py` da v1 apenas no runner. Isso desfaz a ordenação do prefixo e a filtragem dos trechos.

## Mapa de decisões

| ADR | Nível | Decisão |
|---|---|---|
| [0001](docs/adr/0001.md) | solução | Compartilhar só políticas da mesma empresa |
| [0002](docs/adr/0002.md) | solução | Invalidar derivados na reindexação |
| [0003](docs/adr/0003.md) | software | Manual antes da data |
| [0004](docs/adr/0004.md) | software | Filtrar trechos antes do chat |
| [0005](docs/adr/0005.md) | solução | Separar captura e redação |
| [0006](docs/adr/0006.md) | solução | Comparar resultados por identificador |
