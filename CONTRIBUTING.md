# Contributing to LLMCryptoDrift

**An Empirical Framework for Auditing Post-Quantum Cryptographic
Implementation Drift in LLM-Assisted Code Generation**

DOI (reserved): [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

---

## Code of Conduct

By participating, you agree to abide by our
[Code of Conduct](CODE_OF_CONDUCT.md).

---

## Project Status

This repository contains an **empirical pilot study** at version 0.2
(pilot v0.1 + v0.2 complete; v0.3 deferred).

Contributions are welcome in the form of:

- Corrections to factual claims (with sources)
- Suggestions for additional evidence
- Methodological critiques
- Identification of relevant literature
- Reproducibility checks on the 36 existing artifacts

Contributions to the manuscript text itself are limited to the author
listed in `AUTHORS.md`.

---

## How to Contribute

1. **Open an issue** describing the proposed change and its justification.
2. **Provide sources** for any factual claim you propose to add or modify
   (peer-reviewed papers, NIST standards, library documentation, etc.).
3. **Respect the frozen v0.2 scope.** The AST Analyzer v0.2 / L1 Verifier
   v0.2 / T3 Hybrid Specification v0.2 semantic contracts
   (`pilot/verification/L1_implementation/AST_ANALYZER_SPEC_v0.2.md`,
   `T3_HYBRID_SPEC_v0.2.md`) are frozen. Proposals that change them are
   scope extensions (v0.3 candidates) and must be raised in a separate
   issue.
4. **Do not alter the 36 generated artifacts or their verdicts.**
   `pilot/results/**/artifact.py`, `raw_response.txt`, `meta.json`,
   `verdict.json`, `verdict_v02.json` are immutable evidence.
   A reproducibility check should re-run `l1_verifier_v2.py` to
   `verdict_v02.json` and compare byte-for-byte.
5. **Do not add unattributed claims.** Claims must be tied to a specific,
   dated, identifiable source.

---

## What We Will Not Accept

- Claims without sources
- Marketing language or promotional framing
- Generalisations that go beyond the evidence presented
- Claims that conflate "PASS" with cryptographic or runtime correctness
  (see PROJECT_SUMMARY.md, Scientific Constraints §1–§4)
- Re-generation of the 36 artifacts to "fix" their results
- Silent edits to the frozen semantic contracts

---

## Running the acceptance tests locally

```bash
python3 pilot/verification/L1_implementation/test_ast_analyzer_v2.py
```

Expected: 17 tests pass.

---

Reproducibility

See PROJECT_SUMMARY.md §10 for the full reproducibility protocol.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
