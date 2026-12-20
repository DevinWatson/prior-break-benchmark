#!/usr/bin/env python3
"""Verify all PriorBreak Harbor teaser tasks against their oracles and textbook-prior baselines."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks"


def _copy_env_inputs(task_dir: Path, app_dir: Path) -> None:
    env_dir = task_dir / "environment"
    if not env_dir.exists():
        return
    for item in env_dir.iterdir():
        if item.name == "Dockerfile":
            continue
        dst = app_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dst)
        else:
            shutil.copy2(item, dst)


def _run_verifier(task_dir: Path, app_dir: Path, log_dir: Path) -> int:
    env = os.environ.copy()
    env["APP_DIR"] = str(app_dir)
    env["LOG_DIR"] = str(log_dir)
    proc = subprocess.run(
        ["bash", str(task_dir / "tests" / "test.sh")],
        env=env,
        capture_output=True,
        text=True,
    )
    reward_file = log_dir / "reward.txt"
    reward = int(reward_file.read_text().strip()) if reward_file.exists() else 0
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"Verifier crashed for {task_dir.name}: {proc.stderr}")
    return reward


def _write_textbook_baseline(task_name: str, app_dir: Path) -> None:
    """Produce the exact textbook-prior failure mode for each teaser task."""
    if task_name == "zeckendorf-carry-counter":
        # Naive Legendre-Kummer bit-weight formula applied to Zeckendorf arithmetic
        (app_dir / "zeckendorf.py").write_text(
            """def to_zeckendorf_mask(n: int) -> int:
    if n == 0:
        return 0
    fibs = [1, 2]
    while fibs[-1] <= n:
        fibs.append(fibs[-1] + fibs[-2])
    rem, mask = n, 0
    for k in range(len(fibs) - 1, -1, -1):
        if fibs[k] <= rem:
            mask |= 1 << k
            rem -= fibs[k]
    return mask

def is_zeckendorf_carry_free(a: int, b: int) -> bool:
    # Textbook Legendre-Kummer trap: fails on (2, 2), (3, 3), etc.
    return (
        bin(to_zeckendorf_mask(a)).count("1")
        + bin(to_zeckendorf_mask(b)).count("1")
        - bin(to_zeckendorf_mask(a + b)).count("1")
    ) == 0

def kummer_false_positives(limit: int) -> list[tuple[int, int]]:
    return []
"""
        )
    elif task_name == "glitched-prefix-adder":
        # Naive global 4-state associativity check (ignores unreachable state 3 = (G=1, P=1))
        cells = json.loads((app_dir / "cells.json").read_text())
        verdicts = {}
        for name, table in cells.items():
            ce = None
            for a in range(4):
                for b in range(4):
                    for c in range(4):
                        if table[table[a][b]][c] != table[a][table[b][c]]:
                            ce = [a, b, c]
                            break
                    if ce:
                        break
                if ce:
                    break
            verdicts[name] = {
                "valid": ce is None,
                "reachable_mask": 15,
                "counterexample": ce,
            }
        (app_dir / "verdicts.json").write_text(json.dumps(verdicts, indent=2))
    elif task_name == "bit-native-lop3-codes":
        # Textbook ordered 2:4 sparsity (idx0 < idx1) forces 3 LOP3 gates (> 1 budget)
        (app_dir / "circuits.json").write_text(
            json.dumps(
                {
                    "2t4b_e2m1": {
                        "gates": [],
                        "outputs": {"s0": "c0", "m0": "c1", "s1": "c2", "m1": "c3"},
                    },
                    "sparse24_unordered": {
                        "gates": [
                            {"out": "g0", "imm8": 0xE8, "a": "c0", "b": "c1", "c": "c2"},
                            {"out": "g1", "imm8": 0xD4, "a": "c0", "b": "c1", "c": "c2"},
                            {"out": "g2", "imm8": 0xFC, "a": "c0", "b": "c1", "c": "c2"},
                        ],
                        "outputs": {"i0_0": "g0", "i0_1": "g1", "i1_0": "c0", "i1_1": "g2"},
                    },
                },
                indent=2,
            )
        )
    else:
        raise ValueError(f"Unknown task: {task_name}")


def main() -> int:
    tasks = sorted(p for p in TASKS_DIR.iterdir() if p.is_dir())
    if not tasks:
        print("No tasks found.", file=sys.stderr)
        return 1

    all_ok = True
    print(f"{'Task':30s} | {'Oracle':8s} | {'Textbook Baseline':17s}")
    print("-" * 62)

    for task_dir in tasks:
        # 1. Oracle run
        with tempfile.TemporaryDirectory() as tmp:
            app_dir = Path(tmp) / "app"
            log_dir = Path(tmp) / "logs"
            app_dir.mkdir()
            _copy_env_inputs(task_dir, app_dir)
            env = os.environ.copy()
            env["APP_DIR"] = str(app_dir)
            subprocess.run(["bash", str(task_dir / "solution" / "solve.sh")], env=env, check=True)
            oracle_reward = _run_verifier(task_dir, app_dir, log_dir)

        # 2. Textbook-prior baseline run
        with tempfile.TemporaryDirectory() as tmp:
            app_dir = Path(tmp) / "app"
            log_dir = Path(tmp) / "logs"
            app_dir.mkdir()
            _copy_env_inputs(task_dir, app_dir)
            _write_textbook_baseline(task_dir.name, app_dir)
            baseline_reward = _run_verifier(task_dir, app_dir, log_dir)

        oracle_str = "PASS (1)" if oracle_reward == 1 else "FAIL (0)"
        base_str = "FAIL (0, trapped)" if baseline_reward == 0 else "PASS (1, UNEXPECTED)"
        print(f"{task_dir.name:30s} | {oracle_str:8s} | {base_str:17s}")

        if oracle_reward != 1 or baseline_reward != 0:
            all_ok = False

    print("-" * 62)
    if all_ok:
        print("All teaser oracles PASSED (1) and all textbook-prior baselines were TRAPPED (0).")
        return 0
    print("Verification failed!", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
