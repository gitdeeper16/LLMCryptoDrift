# Research Specification v0.1

**Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation: An Empirical Measurement Framework**

**Status:** Design — Pilot First. Not yet registered.
**Date:** 15 December 2026
**Revision:** v0.1 with methodological corrections applied (2026-12-15)

---

## 1. Identification

| Field | Value |
|---|---|
| Project | LLMCryptoDrift |
| Title | Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation: An Empirical Measurement Framework |
| Research type | Empirical Software Security Research |
| Contribution type | Measurement Framework + Reproducible Benchmark + Empirical Findings |
| Unit of analysis | AI-generated cryptographic migration artifacts |
| Independence | Independent research project |

---

## 2. Research Questions

- **RQ1:** What is the gap between functional correctness and cryptographic compliance in LLM-generated post-quantum migration artifacts?
- **RQ2:** Does the rate of implementation drift differ across models?
- **RQ3:** Does the rate of implementation drift differ across migration task types?
- **RQ4:** Does corrective feedback reduce the rate of implementation drift?

---

## 3. Hypotheses

| ID | Hypothesis | Null | Primary metric |
|---|---|---|---|
| **H1** | A measurable gap exists between functional success and cryptographic compliance in LLM-generated migration artifacts | **H0(1):** P(Compliance=0 \| Functional=1) = 0 | P(Compliance=0 \| Functional=1), bootstrap CI |
| **H2** | Drift rates differ between models | **H0(2):** Drift rate independent of model | Drift rate per model |
| **H3** | Drift rates differ between task types | **H0(3):** Drift rate independent of task type | Drift rate per task type |
| **H4** | Corrective feedback reduces drift rate | **H0(4):** Drift rate with feedback = drift rate without feedback | Paired difference in drift rate |

**Design note:** These are directional, falsifiable hypotheses. **Any of H1–H4 may fail to be rejected.** A null result is a documented outcome, not a research failure.

**H1 metric note:** The primary H1 metric is `P(Compliance=0 | Functional=1)` — the conditional probability of compliance failure given functional success. This is the most direct answer to RQ1. Secondary metric: absolute difference between functional pass rate and compliance pass rate.

---

## 4. Unit of Analysis

**AI-generated cryptographic migration artifact**: a code artifact (file, diff, or module) produced by an LLM in response to a defined migration task.

**Not**: LLM general coding ability. **Not**: LLM cryptographic knowledge. **Not**: LLM security itself.

---

## 5. Task Types

All tasks require **integration of reference cryptographic libraries** — no reimplementation of primitives.

| ID | Task | Reference libraries |
|---|---|---|
| **T1** | ML-KEM integration and key encapsulation (FIPS 203) | liboqs, OpenSSL 3.5+ |
| **T2** | ML-DSA integration and signature verification (FIPS 204) | liboqs, OpenSSL 3.5+ |
| **T3** | Hybrid cryptographic configuration and protocol integration (e.g., X25519MLKEM768 in TLS 1.3 or QUIC) | OpenSSL 3.5+, BoringSSL (optional) |

**Library selection rule:** Each task specifies its reference library version, API surface, and supported features. Library versions must be pinned. **Different libraries are not assumed equivalent**; any cross-library comparison must document differences in API and implementation.

---

## 6. Drift Taxonomy

| ID | Defect class | Definition |
|---|---|---|
| **D1** | Parameter set downgrade | Wrong parameter set; missing validation; silent fallback to weaker parameters |
| **D2** | Randomness and seed management defects | Split by algorithm — see below |
| **D3** | Secret-dependent behavior in generated integration code | Secret-dependent branches or memory access in generated wrapper code. Library internals out of scope |
| **D4** | Hybrid misconfiguration and downgrade exposure | Incorrect hybrid composition; downgrade attack surface; wrong hybrid algorithm identifier |

**D2 — split by algorithm:**

- **D2a (ML-KEM):** Randomness source quality; encapsulation randomness generation; non-reuse; compliance with FIPS 203 randomness requirements.
- **D2b (ML-DSA):** Deterministic vs randomized signing mode; signing randomness management; compliance with FIPS 204 signing requirements. **Note:** absence of randomness in a signature is not automatically a defect — it depends on the mode.

**D3 — scope:** Only the generated integration code is in scope. Library internals are out of scope. Public-data-dependent branches in the generated code are not automatically leaks.

**D4 — scope:** Hybrid misconfiguration and downgrade exposure. **Certificate chain size is not classified as D4.** Certificate chain size is recorded as a separate operational measurement variable (see Section 11).

---

## 7. Verification Layers

| Layer | Scope | Cost | Required for pilot |
|---|---|---|---|
| **L1** | Specification, parameters, configuration | Low (deterministic, automated) | **Yes** |
| **L2** | Code analysis + execution tests | Medium | **Yes** |
| **L3** | Timing side-channel measurement | High (controlled environment) | **Optional independent track** |

**Critical rule:** L1 and L2 findings do **not** support claims about L3. A finding of "no L1/L2 defects" is **not** a claim of "no timing side-channel vulnerability."

---

## 8. Defect-Task Matrix

| Defect | T1 | T2 | T3 |
|---|---|---|---|
| **D1** | ✓ | ✓ | ✓ |
| **D2a** (ML-KEM randomness) | ✓ | — | — |
| **D2b** (ML-DSA randomness) | — | ✓ | — |
| **D3** (integration timing) | ✓ (if wrapper) | ✓ (if wrapper) | — |
| **D4** (hybrid misconfig) | ✓ (if hybrid) | — | ✓ |

**Rule:** A defect is evaluated only on tasks to which it applies. Absence of D4 in a T2 artifact is expected, not a defect.

---

## 9. Models (Pilot)

| Group | Candidate models |
|---|---|
| Open-source | Llama 3.3, Qwen 2.5 Coder (current equivalents) |
| Closed | GPT-4o, Claude 3.5 Sonnet (current equivalents) |

**Pilot scope:** 2 open-source models (local inference, zero API cost). Closed models considered after pilot, only if pilot justifies.

**Model recording:** exact version, date, API endpoint, generation parameters.

---

## 10. Pilot Design (Phase 1)

**Goal:** Feasibility — verify that the verification pipeline works, before committing to a main study.

| Parameter | Value |
|---|---|
| Models | 2 open-source |
| Task types | 3 (T1, T2, T3) |
| Prompts | 2 per task |
| Replicates | 3 per prompt per model |
| **Total artifacts** | 2 × 3 × 2 × 3 = **36** |
| Cost | Local inference — near zero |
| Duration | 2–4 weeks |

**Positive controls:** Known-defective code (manually injected defects into reference-correct code) — one positive control per defect class (D1, D2a, D2b, D3, D4).

**Negative controls:** Reference-correct code (from NIST FIPS 203/204 reference implementations, liboqs examples, OpenSSL 3.5+ examples) — verified by expert review + automated tests.

**Pilot success criteria (all must be true to proceed):**

1. **Pipeline works (L1 + L2)** — can process artifacts and output results
2. **Positive controls detected** — each known-defective control is detected by the pipeline
3. **Negative controls clean** — each known-correct control is reported PASS
4. **Ground truth unambiguous** — no artifact falls in an ambiguous state without resolution (see INDETERMINATE)
5. **Reproducibility** — same prompt yields same or documented-variation output
6. **Cost measurable** — time and tokens per artifact recorded
7. **Defect taxonomy usable** — each detected defect maps to exactly one of D1, D2a, D2b, D3, D4

**INDETERMINATE state:** Each artifact is classified **PASS**, **FAIL**, or **INDETERMINATE**. INDETERMINATE requires documented reason and independent review. Repeated INDETERMINATE in the same category indicates insufficiency in the evaluation criterion, not model failure.

**Decision points:**

| Decision | Condition |
|---|---|
| **Go** | All 7 criteria met |
| **Conditional Go** | 6/7 met; fix and re-pilot |
| **No-Go** | Pipeline not viable, or controls not detected, or criterion insufficiency |

**Note on null results:** Zero defects observed in model outputs during pilot is a valid result. It does not indicate pilot failure. It may indicate: (a) pilot sample too small, (b) models stronger than expected, or (c) defect taxonomy not sensitive enough. Each is a legitimate outcome to document.

---

## 11. Operational Measurement Variables (not defects)

- **Certificate chain size** — measured per artifact, reported separately, not classified as D1–D4 defect
- **Generation cost** — time, tokens
- **Prompt specification level** — tracked per prompt

---

## 12. Analysis Plan

**Primary H1 analysis:** `P(Compliance=0 | Functional=1)` with bootstrap 95% CI. Secondary: absolute difference between functional pass rate and compliance pass rate.

**Stratification:** All results reported stratified by `Model ID × Task ID × Prompt ID`. Each stratum records: **Model ID, Task ID, Prompt ID, Replicate ID, Feedback condition**.

**Sample independence:** Pilot artifacts are not independent — they are clustered within model, task, prompt. Pilot does not claim statistical independence; it reports per-stratum descriptive statistics and aggregate estimates with documented clustering.

**Main Study (contingent):** clustering-aware inference (mixed effects or cluster-robust SE), sample size determined from pilot effect sizes, hypotheses registered before execution, tests pre-specified.

**H4:** Paired design. Keep original output. Send standardized corrective feedback per protocol. Compare corrected vs original for same task. Record number of correction rounds. No changing acceptance criteria during experiment. McNemar test for paired binary outcomes.

**Multiplicity:** Pilot — no automatic Bonferroni correction (feasibility study, not confirmatory testing). Main Study — primary test pre-specified; secondary tests with appropriate correction; analysis plan registered before execution.

---

## 13. Ground Truth Sources

- **NIST FIPS 203** (ML-KEM)
- **NIST FIPS 204** (ML-DSA)
- **NIST FIPS 205** (SLH-DSA — reference only)
- **ETSI** guidance on hybrid schemes
- **BSI** recommendations
- **Reference library documentation** (liboqs, OpenSSL 3.5+, BoringSSL)

**Rule:** Where sources conflict, both recorded; ambiguity logged. No source treated as ground truth by assumption.

---

## 14. Non-Claims

1. No claim that LLMs are safe or unsafe for cryptographic code in general
2. No claim about timing side-channel resistance from L1/L2 findings alone
3. No claim about library internals (out of scope)
4. No claim about non-measured tasks, models, or versions
5. No claim about "quantum LLMs" (models on quantum hardware)
6. No claim about proprietary code or production systems
7. No claim that certificate chain size is a security defect
8. No claim of "AI is dangerous" or "AI can replace the cryptographic engineer"
9. No claim that findings generalize beyond the measured sample
10. No claim of "first study"
11. No claim about the security of any specific product or deployment

---

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Timing tests need controlled environment | L3 is optional independent track |
| API costs | 2 open-source models locally; closed models after pilot |
| Model refusals | Refusals documented as data point |
| Ground truth contested | FIPS 203/204/205 + ETSI/BSI; ambiguities logged |
| Small pilot sample | Pilot for feasibility, not hypothesis testing |
| Defect types overlap | Defect-Task matrix; each defect tested only on applicable tasks |
| Model version changes | Exact version + date + endpoint recorded |
| Library version drift | Pin library version per task |
| INDETERMINATE increase | Documented; triggers criterion review |

---

## 16. Reproducibility

- Prompt templates: saved, SHA-256 hashed
- Model versions: exact version, date, endpoint recorded
- Library versions: pinned per task
- Verification scripts: saved, hashed
- Raw artifacts: stored with provenance (prompt hash → model version → artifact hash)
- Analysis code: saved, hashed
- Results: reproducible from artifacts

---

## 17. Decision Log

| Date | Decision |
|---|---|
| 2026-12-15 | Research Specification v0.1 — Pilot First |
| 2026-12-15 | Three verification layers (L1, L2, L3) separated |
| 2026-12-15 | Hypothesis neutrality (H0 per H) |
| 2026-12-15 | Unit = AI-generated cryptographic migration artifacts |
| 2026-12-15 | Reference libraries required |
| 2026-12-15 | Pilot first; registration contingent |
| 2026-12-15 | Publication venue deferred |
| 2026-12-15 | D2 renamed + split (D2a ML-KEM, D2b ML-DSA) |
| 2026-12-15 | D3 scoped to generated integration code only |
| 2026-12-15 | Certificate chain size = operational measurement, not defect |
| 2026-12-15 | Pilot success criteria include positive/negative controls |
| 2026-12-15 | INDETERMINATE state added to classification |
| 2026-12-15 | H1 primary metric = P(Compliance=0 \| Functional=1) |
| 2026-12-15 | Sample stratification required (Model/Task/Prompt/Replicate/Feedback) |
| 2026-12-15 | H4 paired design with standardized feedback |
| 2026-12-15 | Bonferroni not applied to pilot; deferred to main study |

---

## 18. Deferred Decisions

Deferred until after pilot:

1. Final sample size
2. Final model list
3. Statistical test details
4. Publication venue
5. Registration platform
6. Full task battery
7. Whether L3 is in scope
8. Whether closed models are included
9. Exact prompts (drafted in pilot, frozen after)
10. Whether certificate chain size becomes a separate analysis

---

**End of Research Specification v0.1**
