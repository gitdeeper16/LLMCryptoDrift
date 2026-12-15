# OSF Pre-Registration — LLMCryptoDrift v0.3

**Title:** LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts

**Author:** Samir Baladi — Ronin Institute / Rite of Renaissance
**Email:** gitdeeper@gmail.com
**ORCID:** 0009-0003-8903-0029

**Date registered:** 2026-12-15
**Registration type:** OSF Preregistration
**Registry:** OSF Registries
**DOI:** No DOI (OSF ID: osf.io/4fgkd)
**License:** CC BY Attribution 4.0 International (CC-By 4.0)

**Public archives of the completed pilot:**
- Figshare DOI: 10.6084/m9.figshare.35326201 (published)
- Zenodo DOI: 10.5281/zenodo.25233092 (reserved)
- AsPredicted #332,017: https://aspredicted.org/s4f44y.pdf

---

## Overview

### Research questions or hypotheses

H1: Extending L1 Verifier v0.2 with f-string evaluation, ctypes support, dynamic import resolution, and declaration-in-try recognition (L1 v0.3) will reduce the INDETERMINATE count from 18 to at most 9 on the same 36 artifacts.

H2: No verdict among the 16 PASS and 2 FAIL cases from v0.2 will change when re-evaluated by L1 v0.3.

### Foreknowledge of data or evidence

Analyses in this plan have been conducted already. At least some of the analyses described in this analysis plan have been conducted by the authors making this a retrospective registration.

### Explanation of foreknowledge and managing unintended influences

Pilot v0.1 and v0.2 are complete; the 36 artifacts and their v0.2 verdicts are publicly archived (Figshare DOI 10.6084/m9.figshare.35326201; Zenodo DOI 10.5281/zenodo.25233092; AsPredicted #332,017). The v0.3 analyses have not been conducted. Risks are managed as follows:

1. The 36 artifacts are immutable and are not re-generated.
2. L1 Verifier v0.3 and its new acceptance tests are specified and committed before any v0.3 re-evaluation is run.
3. All v0.2 acceptance tests (17/17) must still pass before the re-evaluation.
4. The re-evaluation script is fixed and committed before execution.
5. The full transition matrix v0.2 → v0.3 will be reported regardless of outcome.

---

## Research Design

### Study type

Other (Computational / algorithmic study).

### Intention for causal interpretation

No causal relationship inferred: This study is not intended to inform a causal relationship.

### Blinding of experimental treatments

No blinding is involved.

### Additional blinding during research or analysis

No blinding is used. The analyst is the same person who authored the analyzer. Bias is mitigated by:

1. The 36 artifacts are immutable and already public.
2. L1 Verifier v0.3 and its new acceptance tests are committed before the v0.3 re-evaluation is executed.
3. All 17 v0.2 acceptance tests must still pass before the re-evaluation.
4. The re-evaluation script is fixed and committed before execution.
5. The full transition matrix v0.2 → v0.3 will be reported regardless of outcome.

### Study design

Paired evaluation design (within-subject). Unit of analysis: one LLM-generated Python artifact. N = 36 artifacts, fixed (3 tasks × 2 prompts × 6 runs). Each artifact is evaluated twice: once with L1 Verifier v0.2 (baseline, already archived) and once with L1 Verifier v0.3 (confirmatory). No between-subject condition. No counterbalancing. No randomization. The two verdicts per artifact form a 3×3 transition matrix (PASS/FAIL/INDETERMINATE × PASS/FAIL/INDETERMINATE) with 36 observations.

### Randomization

Not applicable. No randomization is involved.

---

## Sampling

### Data collection procedures

No new data collection. This is a re-evaluation of an existing, publicly archived dataset of 36 LLM-generated Python artifacts (pilot v0.1 and v0.2 of LLMCryptoDrift). The 36 artifacts are immutable and were produced by Gemini 3.5-flash-lite under a fixed system prompt, temperature 0.7, and seeds 1001–1006. The same 36 artifacts are re-evaluated with L1 Verifier v0.3; no artifact is regenerated. The source artifacts and their v0.2 verdicts are archived at Figshare DOI 10.6084/m9.figshare.35326201 (published) and Zenodo DOI 10.5281/zenodo.25233092 (reserved). Inclusion criterion: all 36 artifacts from the pilot. Exclusion criterion: none.

### Sample size

N = 36 observations (one per artifact). Unit of analysis: one artifact. Same sample size in both evaluation conditions (v0.2 baseline and v0.3 confirmatory), because the design is paired within the same artifact set. No between-subject or between-condition variation in sample size.

### Sample size rationale

Fixed. N = 36 is the complete pilot artifact set (3 tasks × 2 prompts × 6 runs). No power analysis. The sample is not statistically powered and results are descriptive. The paired nature of the design (each artifact evaluated twice) provides the basis for the transition-matrix analysis.

### Starting and stopping rules

Starting rule: re-evaluation with L1 Verifier v0.3 begins only after (a) the v0.3 analyzer and its new acceptance tests are committed, and (b) all 17 v0.2 acceptance tests still pass.

Stopping rule: the re-evaluation is terminated when all 36 artifacts have a verdict_v03.json. No stopping rule for new data because no new data are generated.

---

## Variables

### Manipulated variables

None. The study is not randomized and no treatment, condition, or manipulation is administered to the artifacts. The only manipulated factor is the version of the static analyzer (L1 Verifier v0.2 baseline vs L1 Verifier v0.3 confirmatory), applied identically to all 36 artifacts. There are no treatment arms.

### Measured variables

Primary outcome (per artifact): verdict class emitted by L1 Verifier v0.3 — PASS, FAIL, or INDETERMINATE.

Baseline outcome (per artifact): verdict class emitted by L1 Verifier v0.2 — PASS, FAIL, or INDETERMINATE (already archived).

Covariates / subsetting variables:
- Task: T1 (ML-KEM), T2 (ML-DSA), T3 (Hybrid ML-KEM-768 + X25519)
- Prompt: P1 (high specification), P2 (medium specification)
- Run: 01 through 06
- Seed: 1001 through 1006
- Artifact size (raw_response.txt, characters)
- Generation duration (ms)

Diagnostic variables (per artifact): list of limitations emitted by L1 v0.3, list of defects (D1) if any, and evidence items.

### Indices

Derived variables (computed, not measured):

1. **Transition matrix v0.2 → v0.3:** 3×3 counts (PASS/FAIL/INDETERMINATE on rows = v0.2, columns = v0.3), over N = 36.
2. **INDETERMINATE reduction:** count(v0.2 = INDETERMINATE) − count(v0.3 = INDETERMINATE), where count is over the 36 artifacts.
3. **PASS → FAIL count:** number of artifacts with v0.2 = PASS and v0.3 = FAIL.
4. **FAIL → PASS count:** number of artifacts with v0.2 = FAIL and v0.3 = PASS.
5. **Stability rate (H2):** (number of artifacts with v0.2 ∈ {PASS, FAIL} and v0.3 = v0.2) / (number of artifacts with v0.2 ∈ {PASS, FAIL}).
6. **Per-task / per-prompt breakdowns:** counts of v0.3 verdicts within each Task (T1, T2, T3) and each Prompt (P1, P2) subset.

---

## Analysis Plan

### Statistical models

No inferential statistical models. N = 36 is an exploratory pilot sample and is not statistically powered. The primary analysis is a descriptive transition matrix v0.2 → v0.3 over the 36 artifacts.

**Primary descriptive tables:**
- Transition matrix (3×3): rows = v0.2 verdict (PASS, FAIL, INDETERMINATE), columns = v0.3 verdict (PASS, FAIL, INDETERMINATE), cell = count of artifacts (sum = 36).
- Count of INDETERMINATE cases eliminated: count(v0.2 = INDET) − count(v0.3 = INDET).
- Count of PASS → FAIL transitions.
- Count of FAIL → PASS transitions.
- Stability check for H2: (number of artifacts with v0.2 ∈ {PASS, FAIL} and v0.3 = v0.2) / (number of artifacts with v0.2 ∈ {PASS, FAIL}).

**Secondary descriptive tables:**
- Per-task breakdown: counts of v0.3 verdicts within T1, T2, T3.
- Per-prompt breakdown: counts of v0.3 verdicts within P1, P2.
- Per (task, prompt) breakdown: counts of v0.3 verdicts in each of the 6 cells.

**Gatekeeping (before any table is produced):**
- All 17 v0.2 acceptance tests must still pass.
- All new v0.3 acceptance tests must pass.
- If either gate fails, no v0.3 re-evaluation is reported.

### Transformations

No transformations, centering, or recoding. Verdict class is used as a three-level categorical variable (PASS, FAIL, INDETERMINATE). Task (T1, T2, T3), prompt (P1, P2), and run (01..06) are used as categorical identifiers for subsetting only. No numerical scaling or normalization is applied.

### Inference criteria

No p-values, Bayes factors, or model fit indices. Inferences are descriptive only.

Criteria for H1: count(v0.3 = INDETERMINATE) ≤ 9 (at least a 50% reduction from 18). This criterion is descriptive, not a statistical test.

Criteria for H2: zero artifacts among the 16 PASS and 2 FAIL from v0.2 change their verdict when re-evaluated by L1 v0.3.

No one-tailed or two-tailed tests. No multiple-comparison correction (no inferential tests are performed).

### Data inclusion and exclusion

All 36 artifacts are included. No exclusions. No outlier detection or removal. The two parse_ok=false cases (syntax errors) are retained and are expected to remain INDETERMINATE. All observations are used.

### Missing data

No missing data are expected. The 36 artifacts and their v0.2 verdicts are immutable and archived. If a v0.3 verdict is missing for any artifact (for example due to an analyzer crash), the missing verdict is reported as-is and the analysis proceeds with the remaining N; no imputation is performed.

### Other planned analysis

Exploratory: breakdown of v0.3 verdicts by raw_response.txt size and by generation duration.

Exploratory: list of any new limitation categories emitted by L1 v0.3 that were not present in v0.2.

Exploratory: any transition of the form PASS → INDETERMINATE or FAIL → INDETERMINATE, reported per artifact with the raw limitation string.

All exploratory results are reported as descriptive only.

---

## Other

### Context and additional information

This pre-registration is submitted ex-post as a public record of the confirmatory v0.3 analysis plan for LLMCryptoDrift, applied to the same 36 immutable artifacts that were used in pilot v0.1 and v0.2. No artifact is re-generated.

**Public archives of the completed pilot:**
- Figshare DOI: 10.6084/m9.figshare.35326201 (published)
- Zenodo DOI: 10.5281/zenodo.25233092 (reserved)
- AsPredicted #332,017: https://aspredicted.org/s4f44y.pdf

**Source artifacts and verdicts:** 36 artifacts (3 tasks × 2 prompts × 6 runs) produced by Gemini 3.5-flash-lite under a fixed system prompt, temperature 0.7, and seeds 1001–1006. L1 Verifier v0.2 verdicts are already archived.

**Two scientific constraints carry over from the v0.2 pilot and are not being re-tested here:**

1. PASS means the evidence available to static analysis is consistent with the declaration and the task specification; it does not prove cryptographic correctness or runtime correctness.
2. INDETERMINATE is a class of abstention, not an error by the LLM generator.

**v0.3 extends L1 Verifier v0.2 with four features:** f-string and limited .split() evaluation, ctypes binding support, dynamic import resolution, and declaration-in-try recognition. New acceptance tests for v0.3 must pass, and all 17 v0.2 acceptance tests must still pass, before the re-evaluation is executed.

**v0.3 scope is confirmatory only** for the two hypotheses H1 and H2 stated in this plan. Any additional limitation categories, size/duration breakdowns, or novel transition types are reported as exploratory.

The 36 artifacts are not re-generated; the analysis is paired (v0.2 baseline vs v0.3 confirmatory) on the same artifacts.

---

## Metadata

**Contributors:** Samir Baladi

**Resource type:** No resource type

**Description:** Confirmatory pre-registration for LLMCryptoDrift v0.3. Pilot v0.1 and v0.2 are complete (Figshare DOI 10.6084/m9.figshare.35326201; Zenodo DOI 10.5281/zenodo.25233092; AsPredicted #332,017). H1: Extending L1 Verifier v0.2 with f-string evaluation, ctypes support, dynamic import resolution, and declaration-in-try recognition (L1 v0.3) will reduce the INDETERMINATE count from 18 to at most 9 on the same 36 artifacts. H2: No verdict among the 16 PASS and 2 FAIL cases from v0.2 will change. The same 36 immutable artifacts are re-evaluated; no re-generation.

**Registration Type:** OSF Preregistration
**Registry:** OSF Registries
**Date Created:** 2026-12-15 12:15 PM
**Date Registered:** 2026-12-15 12:15 PM

**Subjects:**
- Artificial Intelligence and Robotics
- Software Engineering
- Computer Sciences
- Information Security
- Physical Sciences and Mathematics

**Tags:**
acceptance testing, AST analyzer, compliance auditing, FIPS 203, FIPS 204, implementation drift, L1 Verifier, LLM code generation, LLMCryptoDrift, ML-DSA, ML-KEM, post-quantum cryptography, static analysis

**Affiliated Institutions:** No affiliated institutions
**Funder Names:** No information
**Language:** No language
**License:** CC-By Attribution 4.0 International

**Registration DOI:** No DOI (OSF ID: osf.io/4fgkd)

**APA:** Baladi, S. (2026, December 15). LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts. Retrieved from osf.io/4fgkd

**MLA:** Baladi, Samir. "LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts." OSF, 15 Dec. 2026. Web.

**Chicago:** Baladi, Samir. 2026. "LLMCryptoDrift v0.3 — Confirmatory Extension on the Same 36 Artifacts." OSF. December 15. osf.io/4fgkd.

---

## Files attached to OSF registration

| File | Size | Purpose |
|------|------|---------|
| PROJECT_SUMMARY.md | ~13.5 KB | Consolidated project summary |
| CHANGELOG.md | ~6.2 KB | Version history |
| README.md | ~1.3 KB | Repository root README |
| llmcryptodrift_v0.2.pdf | ~1.8 MB | Full paper PDF |
| LICENSE | ~1.7 KB | Split license (CC BY 4.0 + MIT) |

---

**Center for Open Science**
Terms of Use | Privacy Policy | Status | API | TOP Guidelines
Copyright © 2011-2026
