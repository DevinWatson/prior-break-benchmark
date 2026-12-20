#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"
mkdir -p "$APP_DIR"

cat <<'EOF' > "$APP_DIR/circuits.json"
{
  "2t4b_e2m1": {
    "gates": [],
    "outputs": {
      "s0": "c0",
      "m0": "c1",
      "s1": "c2",
      "m1": "c3"
    }
  },
  "sparse24_unordered": {
    "gates": [
      {
        "out": "g0",
        "imm8": 99,
        "a": "c0",
        "b": "c1",
        "c": "c2"
      }
    ],
    "outputs": {
      "i0_0": "c0",
      "i0_1": "c1",
      "i1_0": "c2",
      "i1_1": "g0"
    }
  }
}
EOF
