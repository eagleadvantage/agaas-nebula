#!/usr/bin/env bash
# WANDR preflight: verify toolchain + keys (names only), clone/update benchmark,
# start the local fetch shim ($0 replacement for the Perplexity fetch path --
# owner ruling 2026-07-14: no new paid keys), and write the clone's .env.
# Exit 0 = ready to run smoke. Exit 2 = missing requirements (listed on stdout).
# NEVER prints secret values.
set -u

CLONE_DIR="${WANDR_CLONE_DIR:-$HOME/.openclaw/benchmarks/wandr}"
REPO_URL="https://github.com/perplexityai/wandr.git"
ENV_FILE="$HOME/.openclaw/workspace/.env"
SHIM="$HOME/.openclaw/workspace/tools/wandr-fetch-shim.py"
SHIM_PORT="${WANDR_SHIM_PORT:-18990}"
SHIM_LOG="$HOME/.openclaw/logs/wandr-fetch-shim.log"
MISSING=0

say() { printf '%s\n' "$*"; }
need() { say "MISSING: $*"; MISSING=1; }

shim_alive() {
  python3 -c "
import urllib.request,sys
try:
    urllib.request.urlopen('http://127.0.0.1:${SHIM_PORT}/v1/responses/ping', timeout=3)
except urllib.error.HTTPError as e:
    sys.exit(0 if e.code == 404 else 1)   # 404 = shim answering correctly
except Exception:
    sys.exit(1)
"
}

# --- toolchain ---
command -v docker >/dev/null 2>&1 || need "docker (install Docker/OrbStack)"
if command -v docker >/dev/null 2>&1; then
  docker info >/dev/null 2>&1 || need "docker daemon not running"
fi
command -v uv >/dev/null 2>&1 || need "uv (brew install uv)"
command -v python3.12 >/dev/null 2>&1 && say "OK: python3.12" \
  || say "NOTE: no system python3.12 -- uv will provision one"

# --- keys: presence by NAME only. OPENAI is the only hard requirement
#     (judge + smoke solver). Perplexity is deliberately NOT required. ---
for k in OPENAI_API_KEY ANTHROPIC_API_KEY EXA_API_KEY; do
  if grep -q "^${k}=." "$ENV_FILE" 2>/dev/null; then
    say "KEY present: $k"
  else
    say "KEY absent:  $k"
  fi
done
grep -q "^OPENAI_API_KEY=." "$ENV_FILE" 2>/dev/null || \
  need "OPENAI_API_KEY (judge + smoke solver -- operator pastes into .env)"

# --- local fetch shim: start if not already answering on SHIM_PORT ---
if [ ! -f "$SHIM" ]; then
  need "shim not found: $SHIM"
elif shim_alive; then
  say "OK: fetch shim already listening on :${SHIM_PORT}"
else
  nohup python3 "$SHIM" --host 0.0.0.0 --port "$SHIM_PORT" >> "$SHIM_LOG" 2>&1 &
  sleep 2
  if shim_alive; then
    say "OK: fetch shim started on :${SHIM_PORT} (log: $SHIM_LOG)"
  else
    need "fetch shim failed to start (see $SHIM_LOG)"
  fi
fi

# --- clone/update (canonical repo; README's ppl-ai URL is a mirror) ---
if [ -d "$CLONE_DIR/.git" ]; then
  git -C "$CLONE_DIR" pull --ff-only >/dev/null 2>&1 && say "OK: clone updated ($CLONE_DIR)" \
    || say "WARN: clone update failed (continuing with existing checkout)"
else
  mkdir -p "$(dirname "$CLONE_DIR")"
  if git clone --depth 1 "$REPO_URL" "$CLONE_DIR" >/dev/null 2>&1; then
    say "OK: cloned $REPO_URL"
  else
    need "clone failed: $REPO_URL"
  fi
fi

# --- clone .env: existing provider keys by name + shim wiring.
#     host.docker.internal because the verifier runs INSIDE the task container. ---
if [ "$MISSING" -eq 0 ]; then
  cd "$CLONE_DIR" || exit 2
  [ -f .env ] || { [ -f .env.example ] && cp .env.example .env; }
  python3 - "$ENV_FILE" "$CLONE_DIR/.env" "$SHIM_PORT" <<'PYEOF'
import re, sys
ws_path, clone_path, port = sys.argv[1], sys.argv[2], sys.argv[3]
ws = open(ws_path).read()
want = {}
for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "EXA_API_KEY"):
    m = re.search(rf"^{k}=(.+)$", ws, re.M)
    if m: want[k] = m.group(1)
want["PERPLEXITY_API_KEY"] = "dummy-local-shim-key"
want["WANDR_FETCH_BASE_URL"] = f"http://host.docker.internal:{port}"
cur = open(clone_path).read().splitlines()
keep = [l for l in cur if l.split("=")[0] not in want]
open(clone_path, "w").write("\n".join(keep + [f"{k}={v}" for k, v in want.items()]) + "\n")
print("OK: clone .env wired (shim URL + dummy key + provider keys by name)")
PYEOF
  uv --no-config sync --locked >/dev/null 2>&1 && say "OK: uv sync" || need "uv sync failed"
  if [ "$MISSING" -eq 0 ] && [ -x ./scripts/wandr ]; then
    ./scripts/wandr check >/dev/null 2>&1 && say "OK: wandr check passed" || need "wandr check failed"
  fi
fi

if [ "$MISSING" -ne 0 ]; then
  say "PREFLIGHT: NOT READY (see MISSING lines above)"
  exit 2
fi
say "PREFLIGHT: READY -- cheapest run: cd $CLONE_DIR && ./scripts/wandr smoke-local"
