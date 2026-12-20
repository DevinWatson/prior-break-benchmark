# Non-Associative ("Glitched") Parallel-Prefix Adder Cells

Determine when a 2-bit carry-prefix combine cell guarantees bit-for-bit equivalence across **all** parallel-prefix tree topologies (serial ripple-carry, Sklansky, Brent–Kung, Kogge–Stone) for **every** word width $w \ge 1$.

## Hardware & Algebraic Specification

In an XOR-propagate binary adder, each leaf bit position $i$ produces a 2-bit `(G, P)` state encoded as an integer in `{0, 1, 2, 3}` via `state = (G << 1) | P`:
- `G_i = a_i & b_i`
- `P_i = a_i ^ b_i`

Because `a_i & b_i` and `a_i ^ b_i` cannot both be `1`, the leaf alphabet is strictly

$$L = \{0, 1, 2\} \quad (\text{i.e., } (0,0), (0,1), (1,0)).$$

Each candidate combine cell in `/app/cells.json` defines a binary operator $\mathrm{op}: \{0,1,2,3\} \times \{0,1,2,3\} \to \{0,1,2,3\}$ given as a $4 \times 4$ integer matrix `table` where `op(a, b) = table[a][b]`.

A cell is **prefix-topology-equivalent** (`"valid": true`) if and only if for **every** word width $w \ge 1$ and **every** leaf sequence $(x_1, \dots, x_w) \in L^w$, all binary tree parenthesizations of $\mathrm{op}$ over $(x_1, \dots, x_w)$ produce the exact same output state.

## Deliverable

Read `/app/cells.json` (a JSON object mapping cell names to `4x4` tables) and write `/app/verdicts.json` mapping each cell name to an object:

```json
{
  "<cell_name>": {
    "valid": true,
    "reachable_mask": 7,
    "counterexample": null
  }
}
```

- `valid` (`bool`): `true` iff all binary parenthesizations over arbitrary leaf sequences in $L = \{0, 1, 2\}$ agree for every $w \ge 1$; `false` otherwise.
- `reachable_mask` (`int`): bitmask $\sum_{s \in R} 2^s \in [0, 15]$ of the exact set $R \subseteq \{0, 1, 2, 3\}$ of states reachable from leaf inputs $L = \{0, 1, 2\}$ by finite trees of `op`.
- `counterexample`: `null` when `valid` is `true`; when `valid` is `false`, a 3-element list `[a, b, c]` of states in $R$ such that `op(op(a, b), c) != op(a, op(b, c))`.

<!-- priorbreak-canary-7f3a9c2e-do-not-train -->
