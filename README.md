<div align="center">

# LLMCryptoDrift

### An Empirical Framework for Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation

*Measuring what the code declares versus what the code actually uses — and abstaining when evidence is insufficient.*

[![Version](https://img.shields.io/badge/Version-0.2%20Pilot-orange)](CHANGELOG.md)
[![Status](https://img.shields.io/badge/Status-pilot%20v0.1%2Bv0.2%20complete-brightgreen)](PROJECT_SUMMARY.md)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo-10.5281%2Fzenodo.25233092-orange)](https://doi.org/10.5281/zenodo.25233092)
[![Figshare DOI](https://img.shields.io/badge/Figshare-10.6084%2Fm9.figshare.35326201-blue)](https://doi.org/10.6084/m9.figshare.35326201)
[![AsPredicted](https://img.shields.io/badge/AsPredicted-%23332%2C017-blueviolet)](https://aspredicted.org/s4f44y.pdf)
[![OSF](https://img.shields.io/badge/OSF-osf.io%2F4fgkd-teal)](https://osf.io/4fgkd)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0003--8903--0029-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0009-0003-8903-0029)
[![Figures](https://img.shields.io/badge/figures-7-blue)](#figures)
[![Acceptance tests](https://img.shields.io/badge/acceptance%20tests-17%2F17-brightgreen)](#acceptance-tests)
[![Artifacts](https://img.shields.io/badge/artifacts-36-blue)](#artifacts)
[![PDF](https://img.shields.io/badge/paper-21%20pages%20%2F%201.8%20MB-red)](paper/llmcryptodrift_v0.2.pdf)
[![PyPI](https://img.shields.io/badge/PyPI-llmcryptodrift-blue?logo=pypi&logoColor=white)](https://pypi.org/project/llmcryptodrift/)

</div>

---

> [!IMPORTANT]
> **Status (v0.2, pilot complete).** Pilot v0.1 (declared compliance) and pilot v0.2 (implementation evidence) are complete on the same 36 artifacts. The v0.2 extension adds import resolution, class constructors, constructor arguments, variable chains, alias handling, a T3 Hybrid legacy parser, and the separation of Kyber* mechanisms from ML-KEM* mechanisms.
>
> **What does not exist yet:** confirmatory v0.3 analyses, f-string/.split() evaluation, ctypes binding support, dynamic import resolution, declaration-in-try recognition, and any claim about cryptographic or runtime correctness. These are open research opportunities, not commitments.
>
> **Scope:** all conclusions apply to the 36 artifacts produced under the frozen protocol (prompt version v0.2, single generator model, temperature 0.7, seeds 1001–1006) and do not generalise beyond them. See `PROJECT_SUMMARY.md` §"Scientific Constraints".

## Contents

- [Overview](#overview)
- [Central question](#central-question)
- [Version history](#version-history)
- [Task design](#task-design)
- [Evidentiary discipline](#evidentiary-discipline)
- [Scope](#scope)
- [What is measured vs. what is claimed](#what-is-measured-vs-what-is-claimed)
- [Key findings](#key-findings)
- [Results](#results)
- [Figures](#figures)
- [Acceptance tests](#acceptance-tests)
- [Artifacts](#artifacts)
- [Methodological choices](#methodological-choices)
- [Open questions](#open-questions)
- [Manuscript](#manuscript)
- [Repository structure](#repository-structure)
- [Repositories](#repositories)
- [What this project does not claim](#what-this-project-does-not-claim)
- [Limitations](#limitations)
- [Citation](#citation)
- [Author](#author)
- [License](#license)

---

## Overview

**LLMCryptoDrift** measures **implementation drift** in LLM-generated post-quantum cryptographic code against a fixed task specification. It compares:

- **declared** compliance (`ALGORITHM`, `PARAMETER_SET`, hybrid components),
- **evidenced** compliance (imports, class constructors, constructor arguments, variable chains — extracted by static AST analysis).

It answers one precise question:

> When LLM-generated PQC code declares an algorithm and parameter set, does the code actually use what it declares — and when static analysis cannot tell, does it abstain rather than guess?

The framework separates three verdict classes that are usually conflated:

- **PASS:** evidence available to static analysis is consistent with the declaration and the task specification.
- **FAIL:** a confirmed contradiction between declaration and evidence (defect code D1).
- **INDETERMINATE:** no confirmed contradiction, but the evidence is insufficient to prove compliance.

It uses a **two-layer verifier** — an AST Analyzer and an L1 Verifier — applied to the **same 36 artifacts** in two pilot iterations (v0.1 and v0.2). A frozen semantic contract and 17 acceptance tests pin the verifier's behavior.

## Central question

> When LLM-generated PQC code declares an algorithm and parameter set, does the code actually use what it declares — and when static analysis cannot tell, does it abstain rather than guess?

**Core contribution:** *A two-layer empirical framework for auditing PQC implementation drift, with explicit abstention and frozen semantic contracts.*

- A naive static check asks: *does the declaration match the spec?*
- **LLMCryptoDrift** asks: *does the declaration match the evidence, and if not, is it provably a mismatch or an abstention?*

## Version history

| Version | Adds | Status | DOI |
|---|---|---|---|
| **v0.2** | AST Analyzer v0.2, L1 Verifier v0.2, T3 Hybrid v0.2, Kyber/ML-KEM separation, 17/17 acceptance tests, 36 v0.2 verdicts, comparative report, 7 data figures | **Current** | [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092) (reserved) |
| **v0.1** | AST Analyzer v0.1, L1 Verifier v0.1, declared-compliance protocol, 36 v0.1 verdicts | Preserved | — |
| **v0.3** | Planned: f-string/.split() evaluation, ctypes binding, dynamic import resolution, declaration-in-try recognition | Deferred | OSF Pre-registration (osf.io/4fgkd), AsPredicted #332,017 |

## Task design

The pilot uses a **3 × 2 × 6 factorial design**:

| Factor | Levels |
|---|---|
| **Task** | T1 = ML-KEM (FIPS 203), T2 = ML-DSA (FIPS 204), T3 = Hybrid (ML-KEM-768 + X25519) |
| **Prompt** | P1 = high specification, P2 = medium specification |
| **Run** | 01 through 06, seeds 1001 through 1006 |

Total: **3 × 2 × 6 = 36 artifacts** (one artifact per cell).

## Evidentiary discipline

**Verdict classes (per artifact):**

| Class | Meaning | Exit code |
|---|---|---|
| **PASS** | Evidence consistent with declaration and task specification | 0 |
| **FAIL** | Confirmed contradiction (defect D1) | 1 |
| **INDETERMINATE** | No confirmed contradiction, evidence insufficient | 2 |

**Limitation categories (v0.2, 18 INDET cases across 8 categories):**

| # | Category | Count |
|---|---|---|
| 1 | dynamic_expression_unsupported | 9 |
| 2 | ctypes_binding | 2 |
| 3 | declaration_in_try_block | 2 |
| 4 | api_typo | 1 |
| 5 | mechanism_name_incomplete | 1 |
| 6 | parse_failure | 1 |
| 7 | hybrid_grammar_unrecognized | 1 |
| 8 | dynamic_import | 1 |

**Rules:**

- A PASS is declared + evidenced compliance, not cryptographic or runtime correctness.
- An INDETERMINATE is a class of abstention, not an error by the LLM generator.
- A FAIL is a confirmed contradiction (D1) — never a guess.

## Scope

**In scope**

- 36 LLM-generated Python artifacts produced by Gemini 3.5-flash-lite.
- Two-layer verifier (AST Analyzer + L1 Verifier), v0.1 and v0.2.
- Two-dimension verdict (PASS/FAIL/INDETERMINATE + limitation categories).
- Frozen semantic contracts (`AST_ANALYZER_SPEC_v0.2.md`, `T3_HYBRID_SPEC_v0.2.md`).
- 17 acceptance tests, 36 artifacts, 36 v0.2 verdicts, 7 data figures.
- Comparative transition matrix v0.1 → v0.2.

**Out of scope**

- Runtime execution and cryptographic correctness.
- Any claim about LLM quality in general.
- Generalisation beyond the 36 artifacts.
- v0.3 analyses (deferred; pre-registered).

**Deferred to future work**

- f-string/.split() evaluation (OQ-01).
- ctypes binding support (OQ-02).
- dynamic import resolution (OQ-03).
- declaration-in-try recognition (OQ-04).
- API typo detection with close-match logic (OQ-05).
- mechanism-name completion for oqs.Signature (OQ-06).
- `"Hybrid "` prefix aliasing (OQ-07).

## What is measured vs. what is claimed

**Documented in v0.2**

- 36 artifacts × 36 v0.2 verdicts under the frozen protocol.
- v0.1 baseline: 21 PASS / 10 FAIL / 5 INDETERMINATE.
- v0.2 result: 16 PASS / 2 FAIL / 18 INDETERMINATE.
- 17/17 acceptance tests, including AT-10 (historical false-PASS) and AT-17 (Kyber768 ≠ ML-KEM-768).
- Transition matrix v0.1 → v0.2: 8 transitions (PASS→PASS 7, PASS→FAIL 1, PASS→INDET 13, FAIL→PASS 8, FAIL→INDET 2, INDET→INDET 3, INDET→FAIL 1, INDET→PASS 1).
- 7 data figures.

**Analytical (computed, not measured)**

- Comparative transition matrix (Section §6.3).
- Limitations breakdown (Section §6.4).
- Per-task and per-prompt breakdowns (Section §6.2).

**Not claimed**

- That PASS implies cryptographic correctness or runtime correctness.
- That INDETERMINATE is a Gemini error.
- That the 36 artifacts form a statistically powered sample.
- That the verifier is complete or free of false positives.
- That hybrid acceptance implies cryptographic equivalence of hybrid constructions.
- That D2/D3/D4 defect classes are exercised in this pilot.
- That the "Hybrid " prefix is a canonical alias.
- That the sample size is sufficient for statistical inference.

## Key findings

| # | Observation | Evidence |
|---|---|---|
| O1 | v0.2 detects 1 previously-missed false-PASS (Kyber768 used against ML-KEM-768 spec) | T1-P1-run04 |
| O2 | v0.2 resolves 8 hybrid false-FAILs under the frozen legacy grammar | T3-P1-run01..05, T3-P2-run01, 03, 06 |
| O3 | v0.2 detects 1 new contradiction (previously parse-failed) | T3-P2-run02 |
| O4 | v0.2 abstains on 13 cases that v0.1 had accepted (dynamic / typo / ctypes / try-block) | 13 PASS → INDET |
| O5 | Kyber768 ≠ ML-KEM-768 (liboqs treats them as distinct mechanisms) | AT-17 |

## Results

| Verdict | v0.1 | v0.2 |
|---|---|---|
| PASS | 21 | 16 |
| FAIL | 10 | 2 |
| INDETERMINATE | 5 | 18 |
| **Total** | **36** | **36** |

![v0.1 vs v0.2 verdicts](figures/fig01_verdicts.png)

*Figure 1: v0.1 vs v0.2 verdict distribution (n = 36).*

## Figures

All figures are stored in `figures/`. The manuscript contains **7 data figures**, referenced via relative paths.

### Figure 1: v0.1 vs v0.2 verdict distribution

<p align="center">
  <img src="figures/fig01_verdicts.png" alt="Figure 1: v0.1 vs v0.2 verdicts" width="900">
</p>

> **Figure 1.** v0.1 vs v0.2 — Verdict distribution (n = 36).

### Figure 2: Transition matrix v0.1 → v0.2

<p align="center">
  <img src="figures/fig02_transition.png" alt="Figure 2: Transition matrix" width="900">
</p>

> **Figure 2.** Transition matrix (v0.1 → v0.2), n = 36.

### Figure 3: Limitations breakdown

<p align="center">
  <img src="figures/fig03_limitations.png" alt="Figure 3: Limitations breakdown" width="900">
</p>

> **Figure 3.** v0.2 — Limitations breakdown (18 INDET cases).

### Figure 4: Per-task verdicts

<p align="center">
  <img src="figures/fig04_per_task.png" alt="Figure 4: Per-task verdicts" width="900">
</p>

> **Figure 4.** Per-task verdict distribution — v0.1 vs v0.2.

### Figure 5: Transition flow

<p align="center">
  <img src="figures/fig05_sankey.png" alt="Figure 5: Transition flow" width="900">
</p>

> **Figure 5.** Transition flow (v0.1 → v0.2), n = 36.

### Figure 6: Artifact size distribution

<p align="center">
  <img src="figures/fig06_artifact_sizes.png" alt="Figure 6: Artifact sizes" width="900">
</p>

> **Figure 6.** Artifact size distribution (n = 36).

### Figure 7: Generation duration per task

<p align="center">
  <img src="figures/fig07_duration.png" alt="Figure 7: Duration per task" width="900">
</p>

> **Figure 7.** Generation duration per task (n = 36).

## Acceptance tests

**v0.2 acceptance tests: 17/17**

| ID | Description | Expected |
|---|---|---|
| AT-01 | oqs variable reference (PARAMETER_SET) | PASS |
| AT-02 | oqs wrong literal ("ML-KEM-512") | FAIL D1 |
| AT-03 | wrong imported class used | FAIL D1 |
| AT-04 | intermediate variable | PASS |
| AT-05 | alias import | PASS |
| AT-06 | silent fallback | FAIL D1 |
| AT-07 | dynamic parameter | INDET |
| AT-08 | hybrid declaration (v0.2) + usage | PASS |
| AT-09 | hybrid wrong param (v0.2) | FAIL D1 |
| AT-10 | historical false-PASS | FAIL D1 |
| AT-11 | import only, no use | INDET |
| AT-12 | conflicting uses | FAIL D1 |
| AT-13 | alias chain | PASS |
| AT-14 | multi-branch | FAIL D1 |
| AT-15 | ambiguous hybrid grammar | INDET |
| AT-16 | task_spec v0.1 + hybrid declaration | FAIL D1 |
| AT-17 | Kyber768 ≠ ML-KEM-768 | FAIL D1 |

**Generator driver mock tests: 4/4**

## Artifacts

**36 artifacts** under `pilot/results/`. Each run directory contains:

- `raw_response.txt` — full response from Gemini (verbatim)
- `artifact.py` — extracted Python code (raw or fenced)
- `meta.json` — generator + generation + extraction metadata
- `verdict.json` — L1 v0.1 verdict (baseline)
- `verdict_v02.json` — L1 v0.2 verdict (current)

The 36 `verdict_v02.json` files are the authoritative v0.2 outputs. The 36 artifacts are immutable evidence.

## Methodological choices

**Model**

| Parameter | Value |
|---|---|
| Unit of analysis | One LLM-generated Python artifact |
| Comparison type | Paired (v0.1 baseline vs v0.2 confirmatory) |
| Verdict classes | PASS / FAIL / INDETERMINATE |
| Evidence extraction | AST Analyzer v0.2 (imports, classes, args, chains, aliases) |
| Decision table | L1 Verifier v0.2 (frozen) |
| Semantic contracts | `AST_ANALYZER_SPEC_v0.2.md`, `T3_HYBRID_SPEC_v0.2.md` |
| Generator | Gemini 3.5-flash-lite, temperature 0.7, seeds 1001–1006 |
| Immutability | 36 artifacts never re-generated |

**Evaluation protocol**

| Step | Method |
|---|---|
| Source selection | 36 artifacts from pilot v0.1 + v0.2 |
| Frozen methodology | `pilot/METHODOLOGY.md` (amendments 1–6) |
| Acceptance tests | 17 AT (v0.2) + 4 mock |
| Comparative synthesis | Transition matrix + per-task + per-prompt |
| Hypotheses | H1–H2 stated, descriptive only |
| Reproducibility | 36 `verdict_v02.json`, 7 figures, 17 tests |

## Open questions

The following are **independent research opportunities**, not commitments.

| ID | Question | Status |
|---|---|---|
| **OQ-01** | f-string + limited `.split()` evaluation to reduce INDET | Open (v0.3) |
| **OQ-02** | ctypes binding support | Open (v0.3) |
| **OQ-03** | dynamic import resolution | Open (v0.3) |
| **OQ-04** | declaration-in-try recognition | Open (v0.3) |
| **OQ-05** | API typo detection with close-match logic | Open (v0.3) |
| **OQ-06** | mechanism-name completion for oqs.Signature | Open (v0.3) |
| **OQ-07** | `"Hybrid "` prefix aliasing | Open (v0.3) |
| **OQ-08** | Generalisation beyond the 36 artifacts | Open (future) |
| **OQ-09** | Cryptographic correctness beyond static compliance | Open (future) |

## Manuscript

A complete manuscript is included in `paper/`:

| File | Description | Size |
|---|---|---|
| `paper/llmcryptodrift_v0.2.md` | Full manuscript (655 lines) | 26 KB |
| `paper/llmcryptodrift_v0.2.html` | HTML rendering | 50 KB |
| `paper/llmcryptodrift_v0.2.pdf` | Final PDF (21 pages, 7 figures) | 1.8 MB |
| `paper/paper.css` | CSS stylesheet | 2 KB |

The manuscript covers:

- Abstract
- 1. Introduction
- 2. Related Work
- 3. Problem Statement
- 4. Methodology
- 5. Pilot v0.1 — Declared Compliance
- 6. Pilot v0.2 — Implementation Evidence
- 7. Empirical Findings
- 8. Discussion
- 9. Threats to Validity
- 10. Conclusion and Future Work
- 11. Experimental Environment
- References
- Appendix A — Acceptance Tests (AT-01..AT-17)
- Appendix B — Artifact Inventory (36)

## Repository structure

```text
LLMCryptoDrift/
├── README.md                              ← this file
├── PROJECT_SUMMARY.md                     ← consolidated summary (15 sections)
├── AUTHORS.md                             ← DOI + ORCID
├── CITATION.cff                           ← CFF 1.2.0
├── CONTRIBUTING.md · CODE_OF_CONDUCT.md   ← community guidelines
├── SECURITY.md · INSTALL.md · DEPLOY.md   ← policy / reproducibility
├── INVENTORY.md                           ← full file inventory
├── OSF_REGISTRATION.md                    ← v0.3 pre-registration text
├── LICENSE                                ← CC BY 4.0 + MIT (split)
├── .gitlab-ci.yml                         ← CI (tests, immutability, schema)
├── .pre-commit-config.yaml                ← Markdown hooks
├── .readthedocs.yaml                      ← ReadTheDocs placeholder
│
├── paper/
│   ├── llmcryptodrift_v0.2.md             ← full manuscript (655 lines)
│   ├── llmcryptodrift_v0.2.html           ← HTML rendering
│   ├── llmcryptodrift_v0.2.pdf            ← 21 pages, 7 figures, 1.8 MB
│   ├── paper.css                          ← CSS stylesheet
│   └── prereg/
│       └── asprereisted_332017.pdf        ← AsPredicted #332,017
│
├── figures/
│   ├── fig01_verdicts.png
│   ├── fig02_transition.png
│   ├── fig03_limitations.png
│   ├── fig04_per_task.png
│   ├── fig05_sankey.png
│   ├── fig06_artifact_sizes.png
│   └── fig07_duration.png
│
└── pilot/
    ├── METHODOLOGY.md                     ← frozen methodology + amendments 1–6
    ├── ENVIRONMENT.md                     ← pinned library versions
    ├── DECISIONS_v1.md                    ← frozen decisions
    ├── PILOT_v0.1_REPORT.md               ← v0.1 results
    ├── PILOT_v0.2_COMPARATIVE_REPORT.md   ← v0.1 vs v0.2 results
    ├── run_pilot.py                       ← generator driver
    ├── prompts/_system_prompt.txt         ← constant system prompt
    ├── tasks/
    │   ├── T1_mlkem/                      ← task_spec + prompts (v0.1 + v0.2)
    │   ├── T2_mldsa/
    │   └── T3_hybrid/
    ├── verification/L1_implementation/
    │   ├── ast_analyzer.py                ← AST Analyzer v0.1
    │   ├── ast_analyzer_v2.py             ← AST Analyzer v0.2
    │   ├── l1_verifier.py                 ← L1 Verifier v0.1
    │   ├── l1_verifier_v2.py              ← L1 Verifier v0.2
    │   ├── test_ast_analyzer_v2.py        ← 17 acceptance tests
    │   ├── AST_ANALYZER_SPEC_v0.2.md
    │   └── T3_HYBRID_SPEC_v0.2.md
    └── results/
        ├── _pilot_test_false_pass/        ← historical false-PASS evidence
        ├── T1/P1/run_01/                  ← v0.1 verdict.json
        ├── T1/P1/run_01_v2/               ← v0.2 verdict_v02.json
        └── ... (36 artifacts total)
```

Repositories

Platform URL
GitHub https://github.com/gitdeeper16/LLMCryptoDrift
GitLab https://gitlab.com/gitdeeper16/LLMCryptoDrift
Gitea https://gitea.com/gitdeeper16/LLMCryptoDrift
Codeberg https://codeberg.org/gitdeeper16/LLMCryptoDrift
Bitbucket https://bitbucket.org/gitdeeper16/LLMCryptoDrift
Website (primary) https://gitdeeper16.github.io/LLMCryptoDrift/
Website (backup) https://llmcryptodrift.netlify.app/
PyPI https://pypi.org/project/llmcryptodrift/

What this project does not claim

· ✖ That PASS implies cryptographic correctness or runtime correctness.
· ✖ That INDETERMINATE is an error by the LLM generator.
· ✖ That the 36 artifacts form a statistically powered sample.
· ✖ That the verifier is complete or free of false positives.
· ✖ That hybrid acceptance implies cryptographic equivalence.
· ✖ That D2/D3/D4 defect classes are exercised in this pilot.
· ✖ That the "Hybrid " prefix is a canonical alias.
· ✖ That the sample size is sufficient for statistical inference.
· ✖ That the 36 artifacts are re-generated under any v0.3 or later analysis.
· ✖ That the audit establishes absence of any undocumented behavior.

Limitations

# Limitation Description
L1 Scope boundary Analysis bounded by the 36 artifacts under the frozen protocol
L2 Evidence granularity Some artifacts contain dynamic expressions that static analysis cannot resolve
L3 Methodology limits An absence of documented evidence does not establish absence of the phenomenon
L4 Comparative limits The comparison is paired, not statistically powered
L5 Defect coverage Only D1 is exercised in v0.1/v0.2; D2/D3/D4 are deferred
L6 Parser coverage The legacy hybrid grammar accepts only ML-KEM-{512,768,1024} + X25519
L7 Hypotheses descriptive H1–H2 are descriptive, not inferential
L8 Negative claims bounded Bounded negative claims do not establish absence
L9 Model coverage Single generator model, single prompt family, single temperature
L10 Scope boundary Results do not generalise beyond the 36 artifacts

Citation

If you use this project, please cite it as:

Baladi, S. (2026). LLMCryptoDrift: An Empirical Framework for Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation (Version 0.2). Zenodo. https://doi.org/10.5281/zenodo.25233092

<details>
<summary><b>BibTeX</b></summary>

```bibtex
@misc{baladi2026llmcryptodrift,
  author    = {Baladi, Samir},
  title     = {LLMCryptoDrift: An Empirical Framework for Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation},
  year      = {2026},
  version   = {0.2},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25233092},
  url       = {https://doi.org/10.5281/zenodo.25233092}
}
```

</details>

<details>
<summary><b>Figshare DOI</b></summary>

Baladi, S. (2026). LLMCryptoDrift v0.2 (Pilot v0.1 + v0.2). Figshare. https://doi.org/10.6084/m9.figshare.35326201

</details>

<details>
<summary><b>AsPredicted (v0.3 pre-registration)</b></summary>

Baladi, S. (2026). LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts. AsPredicted #332,017. https://aspredicted.org/s4f44y.pdf

</details>

<details>
<summary><b>OSF Pre-registration (v0.3)</b></summary>

Baladi, S. (2026). LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts. OSF. https://osf.io/4fgkd

</details>

Author

Samir Baladi — Author and coordinating editor

 
Affiliation Ronin Institute / Rite of Renaissance
Email gitdeeper@gmail.com
ORCID 0009-0003-8903-0029
GitHub gitdeeper16

License

· Documentation and manuscript: CC BY 4.0 (see LICENSE)
· Code (pilot scripts, verifier modules, tests): MIT

---

<div align="center">

LLMCryptoDrift v0.2

An Empirical Framework for Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance

DOI (Zenodo): 10.5281/zenodo.25233092
DOI (Figshare): 10.6084/m9.figshare.35326201
AsPredicted: #332,017
OSF: osf.io/4fgkd
ORCID: 0009-0003-8903-0029

Pilot v0.2 complete. v0.3 deferred.

</div>

---

## Mobile reports view

<p align="center">
  <a href="figures/site-desktop-v2.0.png">
    <img src="figures/site-preview-v2.0-opt.png" alt="LLMCryptoDrift v0.2: mobile view" width="320">
  </a>
</p>

<p align="center">
  <em>LLMCryptoDrift v0.2: manuscript reports on mobile. Select the image to open the full desktop page.</em>
</p>

---
