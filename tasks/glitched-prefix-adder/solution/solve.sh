#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"
export APP_DIR

python3 - <<'EOF'
import json
import os
from pathlib import Path

app_dir = Path(os.environ["APP_DIR"])
cells = json.loads((app_dir / "cells.json").read_text())

verdicts = {}
for name, table in cells.items():
    reachable = {0, 1, 2}
    changed = True
    while changed:
        changed = False
        for a in list(reachable):
            for b in list(reachable):
                v = table[a][b]
                if v not in reachable:
                    reachable.add(v)
                    changed = True

    counterexample = None
    dom = sorted(reachable)
    for a in dom:
        for b in dom:
            for c in dom:
                if table[table[a][b]][c] != table[a][table[b][c]]:
                    counterexample = [a, b, c]
                    break
            if counterexample is not None:
                break
        if counterexample is not None:
            break

    verdicts[name] = {
        "valid": counterexample is None,
        "reachable_mask": sum(1 << s for s in reachable),
        "counterexample": counterexample,
    }

(app_dir / "verdicts.json").write_text(json.dumps(verdicts, indent=2) + "\n")
EOF
