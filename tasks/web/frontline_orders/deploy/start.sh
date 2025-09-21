#!/usr/bin/env bash
set -euo pipefail

FLAG_VALUE="${FLAG:-GOCTF{FRONT_OPERATIONS_XSLT_DOC}}"
mkdir -p /app/secret
printf "<flag>%s</flag>\n" "$FLAG_VALUE" > /app/secret/flag.xml

echo "[*] Flag written to /app/secret/flag.xml"
echo "[*] Starting gunicorn on 0.0.0.0:${PORT:-8000}"

exec gunicorn -w "${WORKERS:-2}" -b "0.0.0.0:${PORT:-8000}" app:app
