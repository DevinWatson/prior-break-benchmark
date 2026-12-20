from __future__ import annotations

import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))


def _reachable(table: list[list[int]]) -> set[int]:
    r = {0, 1, 2}
    changed = True
    while changed:
        changed = False
        for a in list(r):
            for b in list(r):
                v = table[a][b]
                if v not in r:
                    r.add(v)
                    changed = True
    return r


def _is_assoc_on(table: list[list[int]], dom: set[int]) -> bool:
    for a in dom:
        for b in dom:
            for c in dom:
                if table[table[a][b]][c] != table[a][table[b][c]]:
                    return False
    return True


def test_verdicts_file_exists_and_matches_all_cells():
    cells_path = APP_DIR / "cells.json"
    verdicts_path = APP_DIR / "verdicts.json"
    assert verdicts_path.exists(), f"Missing required deliverable: {verdicts_path}"

    cells = json.loads(cells_path.read_text())
    verdicts = json.loads(verdicts_path.read_text())

    assert set(verdicts.keys()) == set(cells.keys()), "Verdict keys must match cells.json exactly"

    for name, table in cells.items():
        entry = verdicts[name]
        r = _reachable(table)
        expected_mask = sum(1 << s for s in r)
        expected_valid = _is_assoc_on(table, r)

        assert entry["reachable_mask"] == expected_mask, (
            f"{name}: wrong reachable_mask {entry['reachable_mask']} != {expected_mask}"
        )
        assert entry["valid"] is expected_valid, (
            f"{name}: wrong valid={entry['valid']} (expected {expected_valid})"
        )

        if expected_valid:
            assert entry["counterexample"] is None, (
                f"{name}: valid cell must have counterexample=null"
            )
        else:
            ce = entry["counterexample"]
            assert isinstance(ce, list) and len(ce) == 3, (
                f"{name}: invalid cell must supply 3-element counterexample"
            )
            a, b, c = ce
            assert a in r and b in r and c in r, (
                f"{name}: counterexample {ce} uses unreachable states outside {sorted(r)}"
            )
            assert table[table[a][b]][c] != table[a][table[b][c]], (
                f"{name}: counterexample {ce} does not violate associativity"
            )


if __name__ == "__main__":
    for _name, _fn in list(globals().items()):
        if _name.startswith("test_") and callable(_fn):
            _fn()
