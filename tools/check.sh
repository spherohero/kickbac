#!/usr/bin/env bash
# Runs the backend and firmware GitHub checks on this PC, all at once. iOS needs macOS.
#   bash tools/check.sh          everything
#   bash tools/check.sh changed  only the halves this branch touches
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
unset PYTHONPATH VIRTUAL_ENV KICKBAC_DB_PATH
# On Nicholas's PC a Linux build called plain "uv" comes first on the path.
UV=$(command -v uv.exe || command -v uv) || { echo "uv is not installed"; exit 1; }
PIO="$UV tool run --python 3.11 --with pip --from platformio==6.1.19 platformio"
[ -d D:/nicho/.platformio ] && export PLATFORMIO_CORE_DIR=D:/nicho/.platformio
logs=$(mktemp -d); trap 'rm -rf "$logs"' EXIT

backend=1 firmware=1
if [ "${1:-}" = changed ]; then
  files=$(git diff --name-only origin/main; git ls-files --others --exclude-standard)
  grep -qE '^(backend|deploy)/|^firmware/(include|src/device_probe|platformio)|^\.github/' <<<"$files" || backend=0
  grep -qE '^firmware/|^\.github/' <<<"$files" || firmware=0
fi

pids=() names=()
start() { # start <name> <folder> <command...>
  local name=$1 folder=$2; shift 2
  names+=("$name")
  ( cd "$folder" && s=$SECONDS && "$@" > "$logs/${#names[@]}" 2>&1; code=$?; echo $((SECONDS - s)) > "$logs/${#names[@]}.time"; exit $code ) &
  pids+=($!)
}

if [ $backend = 1 ]; then
  (cd backend && $UV sync -q --locked --python 3.11) || exit 1
  py=$(ls backend/.venv/Scripts/python.exe backend/.venv/bin/python 2>/dev/null | head -1); py=${py#backend/}
  # Eight at most: 24 workers ran this PC out of memory and one died.
  cores=$("backend/$py" -c "import os, xdist; print('-n', min(8, os.cpu_count() or 1))" 2>/dev/null | tr -d '\r')
  start "backend and deploy tests" backend "$py" -m pytest -q $cores tests ../deploy
  start "HTTP integration" backend "$py" -m pytest -q integration/test_party_http.py integration/test_party_resolve_http.py integration/test_app_readings_http.py
  start "lint" backend "$py" -m ruff check . ../deploy
  start "format" backend "$py" -m ruff format --check . ../deploy
  start "compile" backend "$py" -m compileall -q kickbac ../deploy
  start "simulator" backend "$py" -m kickbac.simulator
  start "Auth0 actions" backend node --test auth0/test-twilio-verify.cjs
fi
if [ $firmware = 1 ]; then
  $PIO pkg install -d firmware -e xiao_device > "$logs/packages" 2>&1 || { cat "$logs/packages"; exit 1; }
  ruff="$UV tool run --from ruff==0.17.1 ruff"
  start "firmware helper lint" . $ruff check --config backend/pyproject.toml firmware/tools firmware/tests
  start "firmware helper format" . $ruff format --check --config backend/pyproject.toml firmware/tools firmware/tests
  start "firmware host tests" . bash firmware/test_host.sh
  start "firmware builds" . $PIO run -d firmware -e xiao_usb -e xiao_wifi -e xiao_device
  [ $backend = 1 ] && start "backend to firmware decoder" backend "$py" -m pytest -q integration/test_firmware_wire.py
fi

failed=0
for i in "${!pids[@]}"; do
  log="$logs/$((i + 1))"
  if wait "${pids[$i]}"; then echo "PASS  ${names[$i]} ($(cat "$log.time")s)"
  else echo "FAIL  ${names[$i]} ($(cat "$log.time")s)"; tail -25 "$log"; failed=1; fi
done
git diff --quiet || echo "NOTE  the working tree has uncommitted changes"
[ $failed = 0 ] && echo "ALL LOCAL CHECKS PASSED at $(git rev-parse --short HEAD) in ${SECONDS}s" || echo "LOCAL CHECKS FAILED in ${SECONDS}s"
exit $failed
