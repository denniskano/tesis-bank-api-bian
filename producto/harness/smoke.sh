#!/bin/sh
set -eu
curl -fsS http://127.0.0.1:8000/health
curl -fsS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/
id=$(curl -fsS -F "files=@producto/ejemplos/contrato-demo.yaml" http://127.0.0.1:8000/evaluations | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "evaluacion $id"
i=0
while [ "$i" -lt 180 ]; do
  status=$(curl -fsS "http://127.0.0.1:8000/evaluations/$id" | python3 -c "import sys,json; print(json.load(sys.stdin)['status'])" || echo reintentando)
  echo "$status"
  if [ "$status" = "lista" ] || [ "$status" = "error" ]; then
    curl -fsS "http://127.0.0.1:8000/evaluations/$id" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(d["status"], d.get("error"))
if d["status"] != "lista":
    raise SystemExit(1)
f = d["result"]["files"][0]
print("signed", f["signed"], "ops", len(f["operations"]), "reported", [r["bian"] for r in f["reported"]])
if not f["signed"] or not f["operations"]:
    raise SystemExit(1)
'
    exit 0
  fi
  i=$((i+1))
  sleep 5
done
echo "la evaluación no terminó"
exit 1
