#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <react-project-path> [react-doctor-args...]" >&2
  exit 64
fi

TARGET="$1"
shift || true

if [[ ! -d "$TARGET" ]]; then
  echo "error: target path is not a directory: $TARGET" >&2
  exit 66
fi

if [[ "${ALLOW_NPX_NETWORK:-}" != "1" ]]; then
  cat >&2 <<'MSG'
error: refusing to download or execute react-doctor without explicit approval.
Set ALLOW_NPX_NETWORK=1 after confirming the target repository doctrine permits
read-only external diagnostics.
MSG
  exit 77
fi

case "$TARGET" in
  *..*) echo "error: target path must not contain '..' segments" >&2; exit 65 ;;
esac

ABS_TARGET="$(cd "$TARGET" && pwd -P)"
REPORT_ROOT="${REACT_DOCTOR_REPORT_ROOT:-/tmp/openclaw-react-doctor-reports}"
STAMP="$(date +%Y%m%dT%H%M%S)"
REPORT_DIR="$REPORT_ROOT/$STAMP"
mkdir -p "$REPORT_DIR"

{
  echo "target=$ABS_TARGET"
  echo "started_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "command=npx -y react-doctor@latest $ABS_TARGET $*"
} > "$REPORT_DIR/metadata.txt"

set +e
npx -y react-doctor@latest "$ABS_TARGET" "$@" > "$REPORT_DIR/stdout.txt" 2> "$REPORT_DIR/stderr.txt"
STATUS=$?
set -e

echo "finished_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$REPORT_DIR/metadata.txt"
echo "exit_status=$STATUS" >> "$REPORT_DIR/metadata.txt"
cat "$REPORT_DIR/stdout.txt"
if [[ -s "$REPORT_DIR/stderr.txt" ]]; then
  cat "$REPORT_DIR/stderr.txt" >&2
fi

echo "report_dir=$REPORT_DIR"
exit "$STATUS"
