# Installation Guide

**LLMCryptoDrift — An Empirical Framework for Auditing Post-Quantum
Cryptographic Implementation Drift in LLM-Assisted Code Generation**

DOI (reserved): [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

---

## What this repository is

An empirical pilot study. The core is:

- `pilot/tasks/` — task specs and prompts (T1, T2, T3)
- `pilot/verification/` — AST Analyzer v0.1/v0.2, L1 Verifier v0.1/v0.2,
  acceptance tests, frozen semantic contracts
- `pilot/results/` — 36 generated artifacts and their verdicts
- `PROJECT_SUMMARY.md` — the consolidated project summary

No production service is deployed. No PyPI package is published.

---

## Reading the documentation

No installation is required.

```bash
git clone <this-repo-url>
cd LLMCryptoDrift
cat PROJECT_SUMMARY.md
```

Other documents to read, in order:

1. PROJECT_SUMMARY.md — start here
2. pilot/PILOT_v0.2_COMPARATIVE_REPORT.md — v0.1 vs v0.2 results
3. pilot/PILOT_v0.1_REPORT.md — v0.1 baseline
4. pilot/METHODOLOGY.md — frozen methodology + amendments 1–6
5. pilot/verification/L1_implementation/AST_ANALYZER_SPEC_v0.2.md
6. pilot/verification/L1_implementation/T3_HYBRID_SPEC_v0.2.md

---

Reproducing the verdicts (no API key required)

The 36 artifacts are already present in pilot/results/. To reproduce
the v0.2 verdicts against those artifacts:

```bash
# from the repository root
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

Or check the acceptance tests:

```bash
python3 pilot/verification/L1_implementation/test_ast_analyzer_v2.py
```

Expected: 17 tests pass.

The mock tests for the generator driver:

```bash
python3 pilot/verification/run_pilot_tests/test_run_pilot.py
```

Expected: 4 tests pass.

---

Re-generating the artifacts (optional, requires API key)

Only if you want to re-run the LLM generation step:

```bash
export GOOGLE_API_KEY="..."
python3 pilot/run_pilot.py \
  --task T1 --prompt P1 --run 01 --seed 1001 --prompt-version v2
```

See pilot/ENVIRONMENT.md for the pinned model and library versions used
during the reported pilot.

---

What this repository does NOT require

· No Docker container
· No database or server
· No .env file inside the repository
· No Python package install for reproducing verdicts (stdlib only for the
  AST Analyzer and L1 Verifier)
· No GPU

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
