"""Compara a execução corrente com a referência versionada."""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).parent
baseline = json.loads((root / "baselines/v1-baseline.json").read_text())
subprocess.run([sys.executable, root / "run.py"], check=True)
current = json.loads((root / "report.json").read_text())
failed = False
for name in sorted(current.keys() | baseline.keys()):
    old = baseline.get(name, {}).get("status", "NOVO")
    row = current.get(name, {})
    status = row.get("status", "AUSENTE")
    required = old != "FAIL" or row.get("incident") or baseline.get(name, {}).get("incident")
    if status != "PASS" and (required or status != "FAIL"):
        failed = True
        print(f"{name} {row.get('incident', '')} baseline={old} agora={status} "
              f"{row.get('reason', 'item ausente ou inválido')}")
print("Gate REPROVADO" if failed else "Gate APROVADO")
sys.exit(int(failed))
