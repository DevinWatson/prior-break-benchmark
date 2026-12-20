# PriorBreak Methodology & Harbor Specification

## 1. Core Thesis

Standard benchmarks primarily measure whether an AI model can recall or recombine established human formalisms. **PriorBreak** measures the complementary frontier capability: **detecting when a human convention, approximation, or textbook impossibility theorem no longer applies—and constructing a machine-verified solution from first principles.**

Every task in PriorBreak satisfies four non-negotiable criteria:

1. **Zero Ambiguity:** Ground truth is defined mathematically or operationally—never by aesthetic opinion or LLM-as-judge rubrics.
2. **Genuine Prior Conflict:** A well-known textbook formula, canonical ordering, or impossibility heuristic directly tempts a wrong answer or false refusal.
3. **True-Impossibility Calibration:** Whenever a task category allows an `"IMPOSSIBLE"` or `"INVALID"` verdict, it includes matched negative controls so an agent cannot game the benchmark by blindly claiming everything is possible.
4. **Harbor-Native Container Execution:** Every task packages its prompt, isolated environment, reference oracle, and hidden test suite in standard Harbor directory layout.

---

## 2. Paired-Twin Evaluation Design

To separate **human-prior lock-in** from general lack of skill, full-suite families pair:

- **Control Twin (`T_std`):** The problem expressed in familiar textbook representation or standard hypotheses.
- **Prior-Shifted Twin (`T_shift`):** An isomorphic or assumption-relaxed problem in a non-standard substrate (e.g., pure bitwise `LOP3`, Zeckendorf radix, unreachable-state don't-care algebra, `Int`-only quadratic rings, or nonlinear physical regimes).

From these pairs we report:

- **Overall Pass Rate:** `Pass(T_shift)`
- **Prior-Lock-In Gap:** `Δ_lock = Pass(T_std) − Pass(T_shift)`
- **False-Impossibility Rate (FIR):** Fraction of constructively solvable prior-shifted instances on which a model asserts impossibility (reported alongside **True-Impossibility Recall** on matched unsolvable controls).

---

## 3. Standard Harbor Task Layout

Each task directory under `tasks/<task-id>/` follows the Harbor convention:

```text
tasks/<task-id>/
├── instruction.md          # Outcome-focused agent prompt (references /app paths)
├── task.toml               # Harbor metadata, timeouts, and failure-mode tags
├── environment/
│   └── Dockerfile          # Isolated runtime container (plus any static input files)
├── solution/
│   └── solve.sh            # Reference oracle solution for maintainer CI
└── tests/
    ├── test.sh             # Verifier entry point writing reward to /logs/verifier/reward.txt
    └── test_outputs.py     # Deterministic pytest verification suite
```

All teaser scripts respect optional `APP_DIR` (default `/app`) and `LOG_DIR` (default `/logs/verifier`) environment variables so they execute identically inside Docker/Harbor containers and in local CI (`scripts/verify_teaser.py`).

---

## 4. Anti-Contamination Strategy

- **20 / 80 Public–Private Split:** ~60 public tasks (to verify format, tooling, and baselines) and ~240 strictly held-out private tasks evaluated on Kaggle Benchmarks.
- **Parameterized Procedural Generators:** Where applicable (e.g., glitched prefix-cell batteries, exotic radix/carry identities, constrained Boolean synthesis bounds, and modified-axiom systems), held-out instances are regenerated from unseen seeds and parameters.
- **Constraint & Axiom Gates:** Formal tasks (Lean 4) and substrate-restricted tasks use static AST checks and `#print axioms` verification to prevent smuggling in banned libraries or floating-point approximations.

---

## 5. Related Benchmarks & Differentiation

PriorBreak fills a specific, unmeasured gap alongside existing 2024–2026 reasoning evaluations:

| Adjacent Benchmark Family | Primary Focus | How PriorBreak Differs |
| :--- | :--- | :--- |
| **Reasoning or Reciting?** (Wu et al., 2024), **GSM-Symbolic** (2024) | Synthetic rule swaps (e.g., base-9 arithmetic, 1-indexed code) and grade-school template perturbations | Moves beyond toy synthetic shifts to **research-grade mathematics, formal proving, bit-native hardware co-design, and quantitative science** inside Harbor containers. |
| **BrokenMath / BrokenArXiv** (2025–2026), **MathTrap300** (2025), **ReliableMath** (2025), **COUNTERMATH** (2025) | **Sycophancy & false-solvability**: detecting whether models hallucinate proofs on *false or unsolvable* problems instead of refusing | Measures the **missing dual**: *false-impossibility reflexes* and *representational lock-in* on genuinely solvable, machine-verified problems—paired with true-impossibility controls to penalize both blind refusal and blind hallucination. |
| **CounterBench** & **Executable Counterfactuals** (2025–2026) | Structural causal models (abduction, intervention, prediction) | Targets mathematical/scientific textbook-prior override, non-human representation synthesis (e.g., `LOP3`, `-0.0` semantics, unreachable-state algebra), and surrogate-vs.-true objective traps rather than causal graph queries. |
| **FrontierMath**, **FormalMATH**, **ARC-AGI** | Overall frontier mathematical difficulty, formal proving, or visual rule induction | Isolates **human-prior rigidity** via paired standard-vs.-shifted twins (`Δ_lock`) and strict substrate/axiom verification gates. |
