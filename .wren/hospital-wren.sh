#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/rohit/frappe-bench/apps/hospital_management"

export WREN_HOME="$ROOT/.wren/hospital-home"
export WREN_PROJECT_HOME="$ROOT/.wren/hospital-wren"
export PYTHONPATH="$ROOT/.wren/python${PYTHONPATH:+:$PYTHONPATH}"

exec "$ROOT/.wren/venv-main/bin/wren" "$@"
--name hospital-local \
  --type mysql \
  --host 127.0.0.1 \
  --port 3306 \
  --database _c771564eb43df39d \
  --user root \
  --password "gCcU41eFd2Sya7MA"