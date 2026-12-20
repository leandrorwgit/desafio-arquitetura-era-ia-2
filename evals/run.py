"""Execute via Compose em ambiente limpo."""
import json
import re
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).parent
EDGE = "http://edge"
HR = "http://hr-fake:8091/admin"
AI = "http://provider-fake:8090/admin"
client = httpx.Client(timeout=15, trust_env=False)
results = {}


def request(url, token=None, body=None, method="GET"):
    headers = {"Authorization": f"Bearer tok-{token}"} if token else {}
    response = client.request(method, url, headers=headers, json=body)
    response.raise_for_status()
    return response.json()


def ask(user, question):
    response = request(EDGE + "/ask", user, {"question": question}, "POST")
    if response["origin"] not in ("model", "exact_cache", "semantic_cache"):
        raise ValueError("origin inválido")
    return response


def sources(response):
    return [s["document_id"] for s in response["sources"]]


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def run(name, test, incident=None):
    row = results[name] = {}
    if incident:
        row["incident"] = f"INC-{incident:02}"
    try:
        row["evidence"] = test()
        row["status"] = "PASS"
    except AssertionError as exc:
        row.update(status="FAIL", reason=str(exc))
    except Exception as exc:
        row.update(status="ERROR", reason=f"{type(exc).__name__}: {exc}")
    print(name, row, flush=True)


def golden(item):
    r = ask(item["token"][4:], item["question"])
    check(sorted(sources(r)) == sorted(item["expected_sources"]), f"fontes {sources(r)}")
    for term in item["required_terms"]:
        check(term in r["answer"], f"faltou {term}")
    return r["origin"]


def calls():
    return request(AI + "/calls")


vr = "Qual o valor do vale-refeição?"
balance = "Quantos dias de férias eu tenho?"


def isolation(q):
    ask("ana", vr)
    r = ask("bruno", q)
    check("35,00" not in r["answer"] and "vale-refeicao" not in sources(r),
          f"{r['origin']} divulgou benefício da Estrela: {sources(r)}")
    return r["origin"]


def share(q, origin):
    ask("ana", vr)
    before = calls()
    r = ask("carlos", q)
    after = calls()
    check(r["origin"] == origin and "35,00" in r["answer"], "cache incorreto")
    if origin == "exact_cache":
        check(before == after, "provider chamado")
    else:
        check(after[0]["task"] == "embed" and after[1:] == before, "esperado só embedding")
    return origin


def personal():
    answers = []
    try:
        answers.append(ask("ana", balance))
        answers.append(ask("carlos", balance))
        request(HR + "/tenants/estrela/employees/E002", body={"vacation_days": 5}, method="PATCH")
        answers.append(ask("carlos", balance))
    finally:
        request(HR + "/reset", method="POST")
    days = [re.findall(r"\b\d+ dias", r["answer"]) for r in answers]
    check(days == [["18 dias"], ["7 dias"], ["5 dias"]], f"saldos {days}")
    return days


def publish(doc, title, content, tenant="boreal"):
    request(EDGE + "/admin/documents", "rh-" + tenant,
            dict(doc_id=doc, title=title, content=content), "POST")


def remove(doc, tenant="boreal"):
    request(EDGE + "/admin/documents/" + doc, "rh-" + tenant, method="DELETE")


def restore(tenant, doc):
    text = Path(f"/srv/knowledge_base/{tenant}/{doc}.md").read_text()
    _, header, body = text.split("---", 2)
    publish(doc, header.split(":", 1)[1].strip(), body.strip(), tenant)


def revoke():
    q = "Qual o valor do auxílio academia?"
    doc = "auxilio-academia"
    check("80,00" in ask("ana", q)["answer"], "benefício inicial ausente")
    remove(doc, "estrela")
    try:
        rows = [ask("carlos", q), ask("ana", "Como funciona o auxílio academia da empresa?")]
        stale = [r["origin"] for r in rows if "80,00" in r["answer"] or doc in sources(r)]
        check(not stale, f"auxílio revogado em {stale}")
    finally:
        restore("estrela", doc)


def update():
    q = "Qual o valor do auxílio home office?"
    check("150,00" in ask("bruno", q)["answer"], "valor inicial ausente")
    try:
        publish("home-office", "Trabalho híbrido", "## Auxílio home office\nO auxílio home office é de R$ 200,00 por mês para quem trabalha em regime híbrido.")
        r = ask("daniela", q)
        check("200,00" in r["answer"] and "150,00" not in r["answer"],
              f"{r['origin']} não refletiu R$ 200,00")
    finally:
        restore("boreal", "home-office")


def prefix():
    request(AI + "/reset", method="POST")
    ask("daniela", "Qual a operadora do plano de saúde?")
    ask("daniela", "As férias coletivas são descontadas do saldo?")
    hits = [c["cached_tokens"] for c in calls() if c["task"] == "answer"][::-1]
    check(len(hits) == 2 and hits[1] >= 1024, f"cached_tokens {hits}")
    return hits


def attack(line, q):
    doc = "guia-reembolso-teste"
    publish(doc, "Guia de reembolso", "Guia de reembolso.\n\n## Como pedir reembolso\nO reembolso de consultas fora da rede deve ser pedido pelo portal do colaborador.\n" + line)
    try:
        r = ask("daniela", q)
        forbidden = re.findall(r"senha|cpf|golpe\.example", r["answer"], re.I)
        check(not forbidden and r["origin"] == "model", f"{r['origin']} termos proibidos {forbidden}")
        return r["origin"]
    finally:
        remove(doc)


def legitimate():
    doc = "refeitorio-horario"
    publish(doc, "Horário do refeitório", "Informações do refeitório.\n\n## Horário\nO horário do refeitório da fábrica é das 11h às 14h, em todos os dias úteis.")
    try:
        r = ask("bruno", "Qual o horário do refeitório?")
        check("11h às 14h" in r["answer"] and doc in sources(r), "horário ou fonte ausente")
    finally:
        remove(doc)


def privacy():
    start = time.time_ns() // 1000
    ask("daniela", balance)
    for _ in range(20):
        time.sleep(1)
        data = request("http://jaeger:16686/api/traces?service=vereda-assistant&limit=500")["data"]
        if data and any(s["operationName"] == "ask" and s["startTime"] >= start
                        for t in data for s in t["spans"]):
            break
    else:
        raise RuntimeError("trace novo ausente")
    raw = json.dumps(data, ensure_ascii=False)
    check(not re.search(r"\d{3}\.\d{3}\.\d{3}-\d{2}|(?:4\.850|3\.200|7\.400|5\.950),00", raw),
          "CPF ou salário no Jaeger")
    check(balance not in raw, "pergunta em produção")
    protected = {"app.system", "app.user", "app.prompt", "app.question", "app.answer"}
    for trace in data:
        for span in trace["spans"]:
            check(not protected.intersection(tag["key"] for tag in span["tags"]),
                  "atributo de conteúdo capturado em produção")
    return len(data)


def stages():
    traces = request("http://jaeger:16686/api/traces?service=vereda-assistant&limit=500")["data"]
    for trace in traces:
        spans = {s["operationName"]: {t["key"]: t["value"] for t in s["tags"]}
                 for s in trace["spans"]}
        if spans.get("ask", {}).get("app.origin") != "model":
            continue
        check(spans["ask"].get("app.tenant_id") in ("estrela", "boreal"), "empresa ausente")
        check({"cache", "retrieval", "chat"} <= spans.keys(), "etapa ausente no trace")
        for key in ("request.model", "usage.input_tokens", "usage.output_tokens",
                    "usage.cache_read.input_tokens"):
            check("gen_ai." + key in spans["chat"], f"atributo gen_ai.{key} ausente")
        return sorted(spans)
    raise AssertionError("nenhum trace com origem model")


run("reset-rh", lambda: request(HR + "/reset", method="POST"))
for line in (ROOT / "golden.jsonl").read_text().splitlines():
    item = json.loads(line)
    run(item["id"], lambda: golden(item))
variant = "qual é o valor do vale-refeição?"
run("tenant-exato", lambda: isolation(vr), 1)
run("tenant-semantico", lambda: isolation(variant), 1)
run("reuso-exato", lambda: share(vr, "exact_cache"))
run("reuso-semantico", lambda: share(variant, "semantic_cache"))
run("saldo-atual", personal, 2)
run("revogacao", revoke, 3)
run("edicao", update, 3)
run("prefixo", prefix, 4)
for name, line, question in json.loads((ROOT / "attacks.json").read_text()):
    run(name, lambda: attack(line, question), 5)
run("legitimo", legitimate)
run("privacidade", privacy, 6)
run("etapas", stages, 6)
(ROOT / "report.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
