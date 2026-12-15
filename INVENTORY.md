# LLMCryptoDrift — Repository Inventory

**An Empirical Framework for Auditing Post-Quantum Cryptographic
Implementation Drift in LLM-Assisted Code Generation**

Version: 0.2 (Pilot v0.1 + v0.2)
Date: 2026-12-15
DOI (reserved): [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

---

## Root documentation

| File | Purpose |
|------|---------|
| `README.md` | Project overview (short) |
| `PROJECT_SUMMARY.md` | Consolidated summary (15 sections, 4 scientific constraints) |
| `AUTHORS.md` | Author and affiliation |
| `CONTRIBUTING.md` | Contribution guidelines |
| `CODE_OF_CONDUCT.md` | Community standards |
| `SECURITY.md` | Security policy |
| `INSTALL.md` | Installation / reproducibility guide |
| `DEPLOY.md` | Deployment / publication policy |
| `INVENTORY.md` | This file |
| `LICENSE` | Split license (CC BY 4.0 + MIT) — if present |
| `.gitignore` | Git ignore rules |

---

## Pilot artifacts and verification

| Path | Purpose |
|------|---------|
| `pilot/METHODOLOGY.md` | Frozen methodology + amendments 1–6 |
| `pilot/ENVIRONMENT.md` | Pinned library versions |
| `pilot/DECISIONS_v1.md` | Frozen generator / evaluator decisions |
| `pilot/PILOT_v0.1_REPORT.md` | v0.1 final report (21 PASS / 10 FAIL / 5 INDET) |
| `pilot/PILOT_v0.2_COMPARATIVE_REPORT.md` | v0.1 vs v0.2 results |
| `pilot/run_pilot.py` | Generator driver (prompt-version aware) |
| `pilot/prompts/_system_prompt.txt` | Constant system prompt (SHA-256 pinned) |
| `pilot/prompts/_system_prompt.json` | System prompt metadata + SHA-256 |

### Task definitions

| Path | Purpose |
|------|---------|
| `pilot/tasks/T1_mlkem/task_spec.json` | ML-KEM task specification |
| `pilot/tasks/T1_mlkem/prompts/` | T1-P1 / T1-P2 prompts (v0.1 + v0.2) |
| `pilot/tasks/T2_mldsa/` | ML-DSA task specification + prompts |
| `pilot/tasks/T3_hybrid/` | Hybrid task specification + prompts |

### Verification modules

| Path | Purpose |
|------|---------|
| `pilot/verification/L1_implementation/ast_analyzer.py` | AST Analyzer v0.1 |
| `pilot/verification/L1_implementation/ast_analyzer_v2.py` | AST Analyzer v0.2 |
| `pilot/verification/L1_implementation/l1_verifier.py` | L1 Verifier v0.1 |
| `pilot/verification/L1_implementation/l1_verifier_v2.py` | L1 Verifier v0.2 |
| `pilot/verification/L1_implementation/test_ast_analyzer_v2.py` | 17 acceptance tests (AT-01..AT-17) |
| `pilot/verification/L1_implementation/AST_ANALYZER_SPEC_v0.2.md` | Frozen v0.2 semantic contract |
| `pilot/verification/L1_implementation/T3_HYBRID_SPEC_v0.2.md` | Frozen legacy hybrid grammar |
| `pilot/verification/run_pilot_tests/test_run_pilot.py` | 4 mock tests (no API) |

### Results (immutable evidence)

| Path | Purpose |
|------|---------|
| `pilot/results/_pilot_test_false_pass/` | Historical false-PASS evidence (kept) |
| `pilot/results/T1/P1/run_01/` | v0.1 run (verdict.json = INDETERMINATE) |
| `pilot/results/T1/P1/run_01_v2/` | v0.2 run (verdict_v02.json = PASS) |
| `pilot/results/T1/P1/run_02_v2/` … `run_06_v2/` | v0.2 runs |
| `pilot/results/T1/P2/run_01_v2/` … `run_06_v2/` | v0.2 runs |
| `pilot/results/T2/P1/run_01_v2/` … `run_06_v2/` | v0.2 runs |
| `pilot/results/T2/P2/run_01_v2/` … `run_06_v2/` | v0.2 runs |
| `pilot/results/T3/P1/run_01_v2/` … `run_06_v2/` | v0.2 runs |
| `pilot/results/T3/P2/run_01_v2/` … `run_06_v2/` | v0.2 runs |

Per-run layout: `raw_response.txt`, `artifact.py`, `meta.json`,
`verdict.json` (v0.1), `verdict_v02.json` (v0.2).

---

## Results summary

| Verdict       | v0.1 | v0.2 |
|---------------|------|------|
| PASS          | 21   | 16   |
| FAIL          | 10   | 2    |
| INDETERMINATE | 5    | 18   |
| Total         | 36   | 36   |

See `PROJECT_SUMMARY.md` §4–§7 and `pilot/PILOT_v0.2_COMPARATIVE_REPORT.md`
for the transition matrix and findings.

---

## Publication record

| Platform | Identifier | Status |
|----------|-----------|--------|
| **Zenodo** | 10.5281/zenodo.25233092 | Reserved (registered at publication) |
| **AsPredicted** | #332,017 | Published |
| **Figshare** | 10.6084/m9.figshare.35326201 | Published |
| **GitHub Release** | (pending) | — |
| **arXiv** | — | Not submitted |
| **OSF Preprints** | — | Not submitted |
| **PyPI** | — | Not applicable (no code) |

---

## Related projects

| Project | Version | DOI | Status |
|---------|---------|-----|--------|
| CryptoDiversity | v0.8.0 | 10.5281/zenodo.25122296 | Published |
| Resilience Dynamics | v0.2 / v0.3.0-pilot | 10.5281/zenodo.25125811 | Published |
| Quantum-AI Convergence | v1.0 | 10.5281/zenodo.25184826 | Published |

---

## License

- **Documentation and manuscript:** CC BY 4.0
- **Code (pilot scripts, verifier modules, tests):** MIT

---

## Author

**Samir Baladi**
Ronin Institute / Rite of Renaissance
- ORCID: [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029)
- Email: gitdeeper@gmail.com
- GitHub: [gitdeeper16](https://github.com/gitdeeper16)

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
