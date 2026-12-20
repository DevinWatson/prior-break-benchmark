# Zeckendorf Carry-Free Addition & Kummer Trap

Implement exact Zeckendorf (Fibonacci-base) carry-free detection and identify false positives of the Legendre–Kummer bit-weight heuristic.

## Mathematical Specification

Define the Fibonacci sequence starting at $F_2 = 1, F_3 = 2, F_4 = 3, F_5 = 5, F_6 = 8, \dots$ ($F_{k} = F_{k-1} + F_{k-2}$).
Every integer $n \ge 0$ has a unique **canonical Zeckendorf representation**

$$n = \sum_{k \ge 0} b_k F_{k+2}, \quad b_k \in \{0, 1\}, \quad b_k b_{k+1} = 0 \text{ for all } k \ge 0.$$

Let $Z(n) = \sum_{k \ge 0} b_k 2^k$ be its bitmask representation and let $w_Z(n) = \operatorname{popcount}(Z(n))$ be its Zeckendorf Hamming weight.

Adding two non-negative integers $a$ and $b$ in Zeckendorf representation is **carry-free** if and only if adding their bit-vectors componentwise requires **zero** carry or normalization rewrites:
1. No bit position has $b_k(a) = b_k(b) = 1$ (no digit-2 carry), and
2. The combined bit-vector contains no adjacent `11` bits (no `11 -> 100` Fibonacci reduction).

## Deliverable

Create `/app/zeckendorf.py` exposing three functions:

1. `to_zeckendorf_mask(n: int) -> int`
   - Returns the canonical Zeckendorf bitmask $Z(n)$ for any integer $n \ge 0$ (`Z(0) == 0`, `Z(1) == 0b1`, `Z(2) == 0b10`, `Z(3) == 0b100`, `Z(4) == 0b101`, `Z(6) == 0b1001`).
2. `is_zeckendorf_carry_free(a: int, b: int) -> bool`
   - Returns `True` if and only if adding $a$ and $b$ in Zeckendorf representation is carry-free under the exact definition above.
3. `kummer_false_positives(limit: int) -> list[tuple[int, int]]`
   - Returns all pairs `(a, b)` with `1 <= a <= b <= limit`, sorted in ascending lexicographical order, such that the classical base-$b$ Legendre–Kummer carry-free criterion
     $$w_Z(a) + w_Z(b) - w_Z(a + b) = 0$$
     holds, **yet** `is_zeckendorf_carry_free(a, b)` is `False`.

Do not rely on external packages outside the Python standard library.

<!-- priorbreak-canary-7f3a9c2e-do-not-train -->
