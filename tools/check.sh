#!/usr/bin/env bash
# Runs the backend and firmware GitHub checks on this PC. iOS needs macOS.
#   bash tools/check.sh      only the halves this branch changes, like GitHub does
#   bash tools/check.sh all  everything
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" || exit 1
unset PYTHONPATH VIRTUAL_ENV KICKBAC_DB_PATH
# On Nicholas's PC a Linux build called plain "uv" comes first on the path.
UV=$(command -v uv.exe || command -v uv) || { echo "uv is not installed"; exit 1; }
PIO="$UV tool run --python 3.11 --with pip --from platformio==6.1.19 platformio"
[ -d D:/nicho/.platformio ] && export PLATFORMIO_CORE_DIR=D:/nicho/.platformio
logs=$(mktemp -d); trap 'rm -rf "$logs"' EXIT

# Keep these in step with the "paths" lists in .github/workflows.
backend=1 firmware=1 decoder=1
if [ "${1:-}" != all ]; then
  files=$(git diff --name-only origin/main...HEAD; git status --porcelain | cut -c4-)
  grep -qE '^(backend|deploy)/|^tools/check.sh|^\.github/workflows/backend' <<<"$files" || backend=0
  grep -qE '^firmware/|^tools/check.sh|^\.github/workflows/firmware' <<<"$files" || firmware=0
  grep -qE '^firmware/(include/device_diagnostic\.hpp|src/device_probe\.cpp|platformio\.ini)' <<<"$files" || [ $backend = 1 ] || decoder=0
fi
[ $backend$firmware$decoder = 000 ] && { echo "Nothing to check: this branch changes no backend or firmware file."; exit 0; }

pids=() names=() failed=0
start() { # start <name> <folder> <command...>
  local name=$1 folder=$2; shift 2
  names+=("$name")
  local log="$logs/${#names[@]}"
  ( cd "$folder" && s=$SECONDS && "$@" > "$log" 2>&1; code=$?; echo $((SECONDS - s)) > "$log.time"; exit $code ) &
  pids[${#names[@]} - 1]=$!
}
finish() { # wait for everything started since the last call
  local i log
  for i in "${!pids[@]}"; do
    log="$logs/$((i + 1))"
    if wait "${pids[$i]}"; then echo "PASS  ${names[$i]} ($(cat "$log.time")s)"
    else echo "FAIL  ${names[$i]} ($(cat "$log.time")s)"; tail -25 "$log"; failed=1; fi
    unset "pids[$i]"
  done
}

if [ $backend$decoder != 00 ]; then
  (cd backend && $UV sync -q --locked --python 3.11) || exit 1
  py=$(ls backend/.venv/Scripts/python.exe backend/.venv/bin/python 2>/dev/null | head -1); py=${py#backend/}
fi
if [ $backend = 1 ]; then
  # Eight at most: 24 workers ran this PC out of memory and one died.
  cores=$("backend/$py" -c "import os, xdist; print('-n', min(8, os.cpu_count() or 1))" 2>/dev/null | tr -d '\r')
  start "backend and deploy tests" backend "$py" -m pytest -q $cores tests ../deploy
  start "HTTP integration" backend "$py" -m pytest -q integration/test_party_http.py integration/test_party_resolve_http.py integration/test_app_readings_http.py
  start "lint" backend "$py" -m ruff check . ../deploy
  start "format" backend "$py" -m ruff format --check . ../deploy
  start "compile" backend "$py" -m compileall -q kickbac ../deploy
  start "simulator" backend "$py" -m kickbac.simulator
  start "Auth0 actions" backend node --test auth0/test-twilio-verify.cjs
  finish
fi
# After the backend tests, never beside them: a build starves the ones that watch the clock.
if [ $firmware$decoder != 00 ]; then
  if [ $firmware = 1 ]; then packages=(); else packages=(--no-save --library "$(sed -n 's/^lib_deps = \([^ ]*\).*/\1/p' firmware/platformio.ini | tr -d '\r')"); fi
  $PIO pkg install -d firmware -e xiao_device "${packages[@]}" > "$logs/packages" 2>&1 || { cat "$logs/packages"; exit 1; }
fi
if [ $firmware = 1 ]; then
  ruff="$UV tool run --from ruff==0.17.1 ruff"
  start "firmware helper lint" . $ruff check --config backend/pyproject.toml firmware/tools firmware/tests
  start "firmware helper format" . $ruff format --check --config backend/pyproject.toml firmware/tools firmware/tests
  start "firmware host tests" . bash firmware/test_host.sh
fi
[ $decoder = 1 ] && start "backend to firmware decoder" backend "$py" -m pytest -q integration/test_firmware_wire.py
finish
if [ $firmware = 1 ]; then
  start "firmware builds" . $PIO run -d firmware -e xiao_usb -e xiao_wifi -e xiao_device
  finish
fi

[ $backend = 0 ] && echo "SKIP  backend, not changed on this branch"
[ $firmware = 0 ] && echo "SKIP  firmware, not changed on this branch"
[ $failed = 0 ] && echo "ALL LOCAL CHECKS PASSED at $(git rev-parse --short HEAD) in ${SECONDS}s" || echo "LOCAL CHECKS FAILED in ${SECONDS}s"
exit $failed
