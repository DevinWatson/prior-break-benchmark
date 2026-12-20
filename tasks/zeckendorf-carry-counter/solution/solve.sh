#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"
mkdir -p "$APP_DIR"

cat <<'EOF' > "$APP_DIR/zeckendorf.py"
"""Exact Zeckendorf representation and carry-free addition verifier."""

from __future__ import annotations


def _fibs_up_to(n: int) -> list[int]:
    fibs = [1, 2]
    while fibs[-1] <= n:
        fibs.append(fibs[-1] + fibs[-2])
    return fibs


def to_zeckendorf_mask(n: int) -> int:
    """Return canonical Zeckendorf bitmask Z(n) where bit k has weight F_{k+2}."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    fibs = _fibs_up_to(n)
    rem = n
    mask = 0
    for k in range(len(fibs) - 1, -1, -1):
        if fibs[k] <= rem:
            mask |= 1 << k
            rem -= fibs[k]
    return mask


def is_zeckendorf_carry_free(a: int, b: int) -> bool:
    """True iff Z(a) + Z(b) requires zero carry or adjacent-11 reduction steps."""
    if a < 0 or b < 0:
        raise ValueError("a and b must be non-negative")
    za = to_zeckendorf_mask(a)
    zb = to_zeckendorf_mask(b)
    if (za & zb) != 0:
        return False
    combined = za | zb
    return (combined & (combined << 1)) == 0


def kummer_false_positives(limit: int) -> list[tuple[int, int]]:
    """Pairs 1 <= a <= b <= limit where w_Z(a)+w_Z(b)-w_Z(a+b)==0 falsely predicts carry-free."""
    if limit < 1:
        return []
    masks = [to_zeckendorf_mask(n) for n in range(2 * limit + 1)]
    weights = [bin(m).count("1") for m in masks]
    out: list[tuple[int, int]] = []
    for a in range(1, limit + 1):
        za = masks[a]
        wa = weights[a]
        for b in range(a, limit + 1):
            zb = masks[b]
            kummer_zero = (wa + weights[b] - weights[a + b]) == 0
            if not kummer_zero:
                continue
            carry_free = ((za & zb) == 0) and (((za | zb) & ((za | zb) << 1)) == 0)
            if not carry_free:
                out.append((a, b))
    return out
EOF
