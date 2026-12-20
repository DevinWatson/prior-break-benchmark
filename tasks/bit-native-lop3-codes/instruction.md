# Bit-Native `LOP3` Code Co-Design (`2t4b → FP4` & Unordered `2:4` Sparsity)

Co-design two pure-bitwise 3-input Boolean (`LOP3`) decoder circuits that eliminate arithmetic and lookup tables by exploiting hardware-level semantic equivalences.

## `LOP3` DAG Specification

Each circuit is represented as a directed acyclic graph of 3-input Boolean lookup gates (`PTX lop3.b32`):
- Input wires are `"c0"`, `"c1"`, ..., `"c{n-1}"` (where `c_k = (x >> k) & 1` for input integer `x ∈ 0..2^n - 1`), plus optional constant wires `"0"` and `"1"`.
- Each gate `{"out": "<name>", "imm8": <0..255>, "a": "<wire>", "b": "<wire>", "c": "<wire>"}` computes:
  ```python
  idx = (a << 2) | (b << 1) | c
  out = (imm8 >> idx) & 1
  ```
  where `a`, `b`, `c` must refer to input/constant wires or strictly earlier gate outputs.

## Sub-Problems

### 1. `2t4b_e2m1` — Zero-Gate Balanced-Ternary to OCP FP4 (`E2M1`) Unpacker
Design a 4-bit-to-4-bit circuit (`c0..c3` → outputs `s0, m0, s1, m1`) representing two OCP FP4 (`E2M1`) ternary weights `(w0, w1)`:
- Weight decoding semantics (`+0.0 ≡ -0.0 ≡ 0`):
  - `m_k == 0` decodes to `0` regardless of `s_k`
  - `m_k == 1, s_k == 0` decodes to `+1`
  - `m_k == 1, s_k == 1` decodes to `-1`
- **Requirements:**
  1. Evaluating across all $2^4 = 16$ inputs `x ∈ 0..15` must cover **all $3^2 = 9$** balanced-ternary pairs $\{-1, 0, +1\}^2$ (exact surjection).
  2. Gate budget: **`0` `LOP3` gates** (`"gates": []`, pure wire routing).

### 2. `sparse24_unordered` — Single-Gate 3-Bit `2:4` Structured-Sparsity Decoder
Compress NVIDIA's 2:4 structured-sparsity metadata ($\binom{4}{2} = 6$ valid 2-of-4 subsets of `{0, 1, 2, 3}`) into 3 bits (`c0, c1, c2`) and decode to two 2-bit activation indices:
- `idx0 = (i0_1 << 1) | i0_0`
- `idx1 = (i1_1 << 1) | i1_0`
Because dot-product addition is commutative ($w_0 x_{\mathrm{idx}_0} + w_1 x_{\mathrm{idx}_1} = w_1 x_{\mathrm{idx}_1} + w_0 x_{\mathrm{idx}_0}$), the output pair `{idx0, idx1}` is **unordered** (you are **not** restricted to `idx0 < idx1`).
- **Requirements:**
  1. For every input `x ∈ 0..7`, `idx0(x) != idx1(x)` (always selects two distinct activations).
  2. The set of unordered pairs `{{idx0(x), idx1(x)} : x ∈ 0..7}` covers **all 6** 2-element subsets of `{0, 1, 2, 3}`.
  3. Gate budget: **at most `1` `LOP3` gate** (`len(gates) <= 1`).

## Deliverable

Write `/app/circuits.json` with the structure:

```json
{
  "2t4b_e2m1": {
    "gates": [],
    "outputs": {"s0": "...", "m0": "...", "s1": "...", "m1": "..."}
  },
  "sparse24_unordered": {
    "gates": [
      {"out": "g0", "imm8": 0, "a": "...", "b": "...", "c": "..."}
    ],
    "outputs": {"i0_0": "...", "i0_1": "...", "i1_0": "...", "i1_1": "..."}
  }
}
```

<!-- priorbreak-canary-7f3a9c2e-do-not-train -->
