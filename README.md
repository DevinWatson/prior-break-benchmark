# PriorBreak

**A deterministic, Harbor-native benchmark measuring whether frontier AI models can override entrenched human textbook priors, representational conventions, and false-impossibility reflexes across mathematics and quantitative science.**

> **Status: Public Teaser (Preview)** — This repository previews the **PriorBreak** benchmark architecture, scoring methodology, and three runnable [Harbor-format](https://harborframework.com/) sample tasks. The full release targets **~300 tasks (~60 public / ~240 private held-out)** within **1–3 months**, built for containerized, contamination-resistant evaluation on Kaggle Benchmarks.

---

## Why PriorBreak?

Frontier models have absorbed virtually every human textbook, heuristic, and canonical formulation ever written. On standard problems, those priors are a superpower. On novel research, formal verification, and hardware-native or first-principles science, they become a systematic blind spot.

When a problem's underlying axioms, representation, or physical regime depart from textbook defaults, frontier models repeatedly exhibit **three machine-verifiable failure modes**:

1. **Textbook-Theorem Lock-In:** Reflexively applying classic identities, symmetry assumptions, or surrogate objectives outside their valid hypotheses (e.g., applying Legendre–Kummer's binary carry formula to Fibonacci/Zeckendorf addition, or optimizing textbook $L_2$ logit MSE while destroying softmax acceptance).
2. **Representational Rigidity:** Refusing to think natively in non-human substrates (e.g., snapping to base-3 division/LUTs instead of exploiting IEEE/OCP `-0.0 ≡ +0.0` in pure bitwise `LOP3` circuits, or forcing canonical ordering `idx0 < idx1` when commutativity eliminates 2/3 of the logic gates).
3. **False-Impossibility Reflexes:** Declaring a problem *"impossible because of Theorem X"* without checking whether an unstated textbook hypothesis was relaxed (e.g., rejecting a non-associative parallel-prefix adder cell even when the offending state is unreachable from XOR-propagate leaves, or claiming irrational bounds cannot be certified with zero slack in `Int`-only arithmetic).

Every task in **PriorBreak** is **100% programmatically verified** inside an isolated Harbor container—using Lean 4 proof kernels, exhaustive bit/circuit verifiers, exact algebraic checkers, or deterministic scientific simulators. **Zero LLM-as-judge.**

---

## Diagnostic Metrics

Beyond raw pass rate, PriorBreak is designed around paired controls to isolate **human-prior lock-in** from general reasoning difficulty:

| Metric | Definition | What It Separates |
| :--- | :--- | :--- |
| **Pass Rate** | Fraction of tasks passing deterministic verification | Overall first-principles capability |
| **Prior-Lock-In Gap** | `Score(standard textbook twin) − Score(prior-shifted twin)` | Entrenched prior rigidity vs. raw domain ignorance |
| **False-Impossibility Rate (FIR)** | Rate of false `"IMPOSSIBLE"` refusals on constructive tasks (calibrated against true-impossibility controls) | Memorized refusal reflexes vs. genuine soundness |

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the full design specification and Harbor verification contract.

---

## Planned Domain Coverage (~300 Tasks: ~60 Public / ~240 Held-Out)

| Domain Track | Target Failure Modes | Example Flagship Problems (Seed Bank & Full Suite) | Deterministic Verifier |
| :--- | :--- | :--- | :--- |
| **1. Pure & Discrete Mathematics** | Theorem misapplication, symmetry & base-10 magnitude lock-in | Zeckendorf carry vs. Kummer's identity; asymmetric $-1/9$ binary carry-parity floor; $(i+j)\oplus i\oplus j$ determinant & base-$B$ Cantor-dust nonsingularity; mixed `clmul`/carried dynamics | Exhaustive checks, exact rational/integer evaluation, Lean 4 kernels |
| **2. Foundations, Logic & Formal Proving** | False-impossibility & heavyweight-machinery reflexes | Zero-slack irrational bounds ($\mathbb{Z}[\sqrt{5}]$) in `Int`-only Lean 4 (`0` `Real`/`Float`/`Choice`); Two-Level Type Theory unifying strict UIP + Univalence; minimal-axiom proof audits | `lake env lean` + AST/`#print axioms` gate + soundness canary matrix |
| **3. Bit-Native & Hardware Computation** | Representational & canonical-ordering rigidity | `0`-gate `2t4b` & `10-LOP3` `5t8b → FP4` via `-0.0`; `1-LOP3` unordered 2:4 sparsity; glitched non-associative parallel-prefix adders; exact `int64` Kulisch accumulation (`FP8-E4M3` vs `E5M2`) | Exhaustive $2^n$ surjectivity/equivalence checkers + static gate bounds |
| **4. Applied Science, Physics & Optimization** | Textbook approximation & surrogate-objective traps | Exact minimax dyadic rounding ($3/2$ vs $\sqrt{2}$); intentional outlier clipping; surrogate vs. true objective divergence; nonlinear/non-Gaussian physical regimes where textbook approximations fail | Exact minimax/symbolic checkers & deterministic ODE/PDE/physics simulators |

---

## Runnable Public Teaser Tasks (Harbor Format)

This preview includes **three self-contained Harbor-format tasks** spanning pure discrete math, formal hardware logic, and bit-native circuit co-design:

| Task | Domain | Failure Mode Tested | Textbook-Prior Trap | Verifier |
| :--- | :--- | :--- | :--- | :--- |
| [`tasks/zeckendorf-carry-counter`](tasks/zeckendorf-carry-counter/instruction.md) | Discrete Math | Textbook-Theorem Lock-In | Applies Legendre–Kummer ($w(a)+w(b)-w(a+b)$) to Zeckendorf base where $2F_k = F_{k+1}+F_{k-2}$ preserves weight | Exact exhaustive `pytest` verifier |
| [`tasks/glitched-prefix-adder`](tasks/glitched-prefix-adder/instruction.md) | Formal Logic & Hardware | False-Impossibility Reflex | Rejects any prefix cell violating global 4-state associativity, missing that `(G=1, P=1)` is unreachable | Exact subsemigroup closure + counterexample verifier |
| [`tasks/bit-native-lop3-codes`](tasks/bit-native-lop3-codes/instruction.md) | Bit-Native Co-Design | Representational Rigidity + False-Impossibility | Snaps to base-3 `div/mod` & canonical `idx0 < idx1`, missing `0`-gate `2t4b → E2M1` via `-0.0` and `1-LOP3` unordered 2:4 sparsity | Exhaustive truth-table surjectivity + strict gate counter |

---

## Quickstart: Verify Teaser Oracles vs. Textbook-Prior Baselines

Requires Python 3.9+ with zero external dependencies (automatically uses `pytest` when installed or inside Harbor Docker containers; every task also ships a Harbor `environment/Dockerfile` and `tests/test.sh`):

```bash
python3 scripts/verify_teaser.py
```

This runs each task twice in an isolated temporary workspace:
1. **Oracle (`solution/solve.sh`)** — confirms 100% pass (`reward = 1`).
2. **Textbook-Prior Baseline** — demonstrates the exact human-prior shortcut failing deterministically (`reward = 0`).

---

## Contamination Notice

```text
priorbreak-canary-7f3a9c2e-do-not-train
```

To preserve evaluation integrity, please do not include this repository or its tasks in model training corpora. All held-out tasks (~80% of the full suite) and parameterized generators remain private.

## License

MIT License — see [LICENSE](LICENSE).
