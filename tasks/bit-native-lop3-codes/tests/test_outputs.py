from __future__ import annotations

import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))


def _eval_dag(spec: dict, n_inputs: int, x: int, required_outputs: tuple[str, ...]) -> dict[str, int]:
    wires: dict[str, int] = {"0": 0, "1": 1}
    for k in range(n_inputs):
        wires[f"c{k}"] = (x >> k) & 1

    gates = spec["gates"]
    assert isinstance(gates, list), "'gates' must be a list"
    for g in gates:
        out_name = g["out"]
        assert isinstance(out_name, str) and out_name not in wires, (
            f"Duplicate or invalid gate output name: {out_name}"
        )
        imm8 = g["imm8"]
        assert isinstance(imm8, int) and 0 <= imm8 <= 255, f"Invalid imm8: {imm8}"
        a = wires[g["a"]]
        b = wires[g["b"]]
        c = wires[g["c"]]
        idx = (a << 2) | (b << 1) | c
        wires[out_name] = (imm8 >> idx) & 1

    outputs = spec["outputs"]
    return {name: wires[outputs[name]] for name in required_outputs}


def _load_circuits() -> dict:
    path = APP_DIR / "circuits.json"
    assert path.exists(), f"Missing required deliverable: {path}"
    return json.loads(path.read_text())


def test_2t4b_zero_gate_e2m1_surjection():
    data = _load_circuits()
    spec = data["2t4b_e2m1"]
    assert len(spec["gates"]) == 0, f"Expected 0 LOP3 gates for 2t4b_e2m1, got {len(spec['gates'])}"

    seen: set[tuple[int, int]] = set()
    for x in range(16):
        out = _eval_dag(spec, 4, x, ("s0", "m0", "s1", "m1"))
        w0 = 0 if out["m0"] == 0 else (-1 if out["s0"] == 1 else 1)
        w1 = 0 if out["m1"] == 0 else (-1 if out["s1"] == 1 else 1)
        seen.add((w0, w1))

    expected = {(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    assert seen == expected, f"Image missed ternary pairs: {expected - seen}"


def test_sparse24_unordered_single_lop3():
    data = _load_circuits()
    spec = data["sparse24_unordered"]
    assert len(spec["gates"]) <= 1, (
        f"Expected <= 1 LOP3 gate for sparse24_unordered, got {len(spec['gates'])}"
    )

    covered: set[frozenset[int]] = set()
    for x in range(8):
        out = _eval_dag(spec, 3, x, ("i0_0", "i0_1", "i1_0", "i1_1"))
        idx0 = (out["i0_1"] << 1) | out["i0_0"]
        idx1 = (out["i1_1"] << 1) | out["i1_0"]
        assert idx0 != idx1, f"Input x={x} produced duplicate index ({idx0}, {idx1})"
        covered.add(frozenset((idx0, idx1)))

    expected = {frozenset((i, j)) for i in range(4) for j in range(i + 1, 4)}
    assert covered == expected, f"Missed 2:4 subsets: {expected - covered}"


if __name__ == "__main__":
    for _name, _fn in list(globals().items()):
        if _name.startswith("test_") and callable(_fn):
            _fn()
