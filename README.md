# LLMCryptoDrift

**An Empirical Framework for Auditing Post-Quantum Cryptographic
Implementation Drift in LLM-Assisted Code Generation**

**DOI (Zenodo, reserved):** [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)
**DOI (Figshare, published):** [10.6084/m9.figshare.35326201](https://doi.org/10.6084/m9.figshare.35326201)
**Version:** 0.2 (Pilot v0.1 + v0.2 complete; v0.3 deferred)
**Date:** 2026-12-15
**License:** CC BY 4.0 (documentation) + MIT (code)

---

## What this project is

An empirical pilot study that measures **implementation drift** in
LLM-generated post-quantum cryptography (PQC) code against a fixed
task specification. It compares:

- **declared** compliance (`ALGORITHM = ...`, `PARAMETER_SET = ...`,
  hybrid components)
- **evidenced** compliance (imports, class constructors, constructor
  arguments, variable chains — extracted by static AST analysis)

Two pilot iterations were executed on the same 36 generated artifacts
(3 tasks × 2 prompts × 6 runs). v0.1 measured declared compliance only;
v0.2 extends this with implementation-level evidence and a T3 hybrid
legacy parser.

**It does NOT prove cryptographic correctness.** See
`PROJECT_SUMMARY.md` §"Scientific Constraints" for the four explicit
constraints.

---

## Quick start

1. **`PROJECT_SUMMARY.md`** — start here (15 sections, 4 constraints,
   full results)
2. **`pilot/PILOT_v0.2_COMPARATIVE_REPORT.md`** — v0.1 vs v0.2 results
3. **`pilot/PILOT_v0.1_REPORT.md`** — v0.1 baseline
4. **`pilot/METHODOLOGY.md`** — frozen methodology + amendments 1–6
5. **`pilot/verification/L1_implementation/AST_ANALYZER_SPEC_v0.2.md`**
   — frozen v0.2 semantic contract
6. **`pilot/verification/L1_implementation/T3_HYBRID_SPEC_v0.2.md`**
   — frozen legacy hybrid grammar

---

## Current stage

**Pilot v0.2 complete.** Pilot v0.1 preserved. v0.3 deferred.
See `PROJECT_SUMMARY.md` §13 for v0.3 proposals.

| Verdict       | v0.1 | v0.2 |
|---------------|------|------|
| PASS          | 21   | 16   |
| FAIL          | 10   | 2    |
| INDETERMINATE | 5    | 18   |
| Total         | 36   | 36   |

---

## Repository structure

```

LLMCryptoDrift/
├── README.md                              ← this file
├── PROJECT_SUMMARY.md                     ← consolidated summary (15 sections)
├── AUTHORS.md                             ← DOI 10.5281/zenodo.25233092
├── CITATION.cff                           ← CFF 1.2.0
├── CONTRIBUTING.md · CODE_OF_CONDUCT.md   ← community guidelines
├── SECURITY.md · INSTALL.md · DEPLOY.md   ← policy / reproducibility
├── INVENTORY.md                           ← full file inventory
├── LICENSE                                ← CC BY 4.0 + MIT (split)
│
├── pilot/
│   ├── METHODOLOGY.md                     ← frozen methodology
│   ├── ENVIRONMENT.md                     ← pinned library versions
│   ├── DECISIONS_v1.md                    ← frozen decisions
│   ├── PILOT_v0.1_REPORT.md               ← v0.1 results (21/10/5)
│   ├── PILOT_v0.2_COMPARATIVE_REPORT.md   ← v0.1 vs v0.2
│   ├── run_pilot.py                       ← generator driver
│   ├── prompts/_system_prompt.txt         ← constant system prompt
│   ├── tasks/
│   │   ├── T1_mlkem/                      ← task_spec + prompts (v0.1 + v0.2)
│   │   ├── T2_mldsa/
│   │   └── T3_hybrid/
│   ├── verification/L1_implementation/
│   │   ├── ast_analyzer.py                ← AST Analyzer v0.1
│   │   ├── ast_analyzer_v2.py             ← AST Analyzer v0.2
│   │   ├── l1_verifier.py                 ← L1 Verifier v0.1
│   │   ├── l1_verifier_v2.py              ← L1 Verifier v0.2
│   │   ├── test_ast_analyzer_v2.py        ← 17 acceptance tests
│   │   ├── AST_ANALYZER_SPEC_v0.2.md
│   │   └── T3_HYBRID_SPEC_v0.2.md
│   └── results/
│       ├── _pilot_test_false_pass/        ← historical false-PASS evidence
│       ├── T1/P1/run_01/                  ← v0.1 (verdict.json)
│       ├── T1/P1/run_01_v2/               ← v0.2 (verdict_v02.json)
│       └── ... (36 artifacts total)
│
├── specs/                                 ← earlier design documents
├── logs/                                  ← CHANGELOG
├── references/                            ← bibliography (BibTeX)
└── benchmarks/                            ← benchmark definitions

```

---

## Reproducibility

Reproduce the v0.2 verdicts against the 36 existing artifacts (no API key
required):

```bash
for task in T1 T2 T3; do
  for prompt in P1 P2; do
    for run in 01 02 03 04 05 06; do
      case $task in
        T1) tdir="T1_mlkem" ;;
        T2) tdir="T2_mldsa" ;;
        T3) tdir="T3_hybrid" ;;
      esac
      python3 pilot/verification/L1_implementation/l1_verifier_v2.py \
        "pilot/results/$task/$prompt/run_${run}_v2/artifact.py" \
        --task-spec "pilot/tasks/$tdir/task_spec.json" \
        --output    "pilot/results/$task/$prompt/run_${run}_v2/verdict_v02.json"
    done
  done
done
```

Acceptance tests:

```bash
python3 pilot/verification/L1_implementation/test_ast_analyzer_v2.py
# expected: 17 tests pass
```

Mock tests:

```bash
python3 pilot/verification/run_pilot_tests/test_run_pilot.py
# expected: 4 tests pass
```

See INSTALL.md for full instructions, including optional API-based
re-generation.

---

Independence

This is an independent research project. It is not a derivative of
QuantGuard, ChronoCert, QuantPlan, Q-Migrate, CryptoDiversity,
Resilience Dynamics, or Quantum-AI Convergence.

---

Citation

See CITATION.cff. If you use this work, please cite:

Baladi, S. (2026). LLMCryptoDrift: An Empirical Framework for
Auditing Post-Quantum Cryptographic Implementation Drift in
LLM-Assisted Code Generation (Version 0.2). Zenodo.
https://doi.org/10.5281/zenodo.25233092

---

License

· Documentation and manuscript: CC BY 4.0
· Code (pilot scripts, verifier modules, tests): MIT

See LICENSE.

---

Status: Pilot v0.2 complete. v0.3 deferred.
Date: 2026-12-15
