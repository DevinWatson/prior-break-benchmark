#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"
LOG_DIR="${LOG_DIR:-/logs/verifier}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$LOG_DIR"

if command -v pytest >/dev/null 2>&1; then
  RUNNER=(pytest -q)
else
  RUNNER=(python3)
fi

if APP_DIR="$APP_DIR" "${RUNNER[@]}" "$SCRIPT_DIR/test_outputs.py"; then
  echo "1" > "$LOG_DIR/reward.txt"
  exit 0
else
  echo "0" > "$LOG_DIR/reward.txt"
  exit 1
fi
