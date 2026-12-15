# Changelog — LLMCryptoDrift

## v0.1 — 2026-12-15

### Initial specification

- Research Specification v0.1 created (Pilot First).
- Project name: **LLMCryptoDrift**.
- Basic structure: `README.md`, `specs/research_specification_v0.1.md`, `logs/CHANGELOG.md`.

### Methodological corrections applied

- **D2** renamed to "Randomness and seed management defects"; split into D2a (ML-KEM) and D2b (ML-DSA).
- **D3** scoped to "Secret-dependent behavior in generated integration code"; library internals out of scope.
- **Certificate chain size** removed from D4; treated as operational measurement variable.
- **Pilot success criteria:** positive and negative controls added; "at least one defect observed" removed.
- **INDETERMINATE** state added to artifact classification.
- **H1 primary metric:** `P(Compliance=0 | Functional=1)`.
- **Sample stratification** recorded: Model ID, Task ID, Prompt ID, Replicate ID, Feedback condition.
- **H4 design:** paired comparison with standardized corrective feedback.
- **Bonferroni correction** deferred from pilot to main study.
- **Library treatment:** pinned versions; no assumed equivalence.

### Not yet started

- Pilot components (`tasks/`, `prompts/`, `controls/`, `verification/`, `results/`, `analysis/`).
- Pre-registration (AsPredicted / OSF).
- Publication.
