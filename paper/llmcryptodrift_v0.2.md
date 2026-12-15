# LLMCryptoDrift: An Empirical Framework for Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation

**Samir Baladi**
Ronin Institute / Rite of Renaissance
ORCID: [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029)
Email: gitdeeper@gmail.com

**DOI:** [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)
**Pre-registration (AsPredicted #332,017):** [https://aspredicted.org/s4f44y.pdf](https://aspredicted.org/s4f44y.pdf)
**Version:** 0.2 (Pilot v0.1 + v0.2)
**Date:** 2026-12-15
**License:** CC BY 4.0 (documentation) + MIT (code)

---

## Abstract

Large language models increasingly generate code that touches cryptographic
primitives. A recurring concern is that such code may be *functionally
correct* while *cryptographically drifting*: it executes, its tests may pass,
yet its actual usage of algorithms, parameter sets, or library APIs diverges
from the specification it claims to implement. We call this phenomenon
**implementation drift**, and we present LLMCryptoDrift, a framework for
measuring it empirically.

LLMCryptoDrift fixes a three-task specification (ML-KEM, ML-DSA, and a
hybrid ML-KEM-768 + X25519 construction), a two-level prompt design (high
and medium specification), and a six-run factorial sample (3 × 2 × 6 = 36
artifacts). A single LLM generator produces all 36 artifacts under a
constant system prompt and fixed temperature. Two verification layers
evaluate the artifacts without re-generation: an AST Analyzer that
extracts declared and evidenced compliance, and an L1 Verifier that applies
a PASS / FAIL / INDETERMINATE decision table.

We report two pilot iterations on the *same* 36 artifacts. Pilot v0.1
measures **declared compliance** (ALGORITHM and PARAMETER_SET declarations,
plus silent-fallback detection). Pilot v0.2 adds **implementation
evidence** (import resolution, class constructors, constructor arguments,
variable chains, alias handling), a T3 Hybrid legacy parser, and the
separation of Kyber* mechanisms from ML-KEM* mechanisms (per liboqs
documentation, Kyber768 is *not* an alias of ML-KEM-768).

| Verdict | v0.1 | v0.2 |
|---------|------|------|
| PASS | 21 | 16 |
| FAIL | 10 | 2 |
| INDETERMINATE | 5 | 18 |
| Total | 36 | 36 |

The transition matrix is the principal empirical result. v0.2 **detects
1 previously-missed false-PASS** (a Kyber768 use against an ML-KEM-768
specification), **resolves 8 hybrid false-FAILs**, **detects 1 new
contradiction**, and **reports 13 previously-passing cases as
INDETERMINATE** because implementation evidence cannot be extracted from
dynamic expressions (f-string, `.split()`), API typos, `ctypes` bindings,
or declarations inside `try/except` blocks. We treat these as explicit
abstention categories, not as failures, and we list seven concrete v0.3
extensions to reduce them.

LLMCryptoDrift does not certify cryptographic correctness. PASS means
the evidence available to static analysis is consistent with the
declaration and the task specification; it does not prove runtime or
cryptographic correctness.

---

## 1. Introduction

### 1.1 Motivation

In 2024–2025, the U.S. National Institute of Standards and Technology
finalized the first post-quantum cryptography standards: FIPS 203 for
ML-KEM (key encapsulation) and FIPS 204 for ML-DSA (digital signatures).
These standards specify not only algorithms but also exact parameter
sets (e.g. ML-KEM-768, ML-DSA-65) and their relationships to reference
implementations such as liboqs and OpenSSL.

As LLM-assisted code generation becomes routine in cryptographic
engineering, a distinct failure mode emerges. The generated code may:

- declare `PARAMETER_SET = "ML-KEM-768"` and then call
  `oqs.KeyEncapsulation("Kyber768")` — a **pre-standard** mechanism that
  is *not* equivalent to FIPS 203's ML-KEM-768;
- fall back silently from ML-KEM-768 to ML-KEM-512 inside a `try/except`
  block;
- use an API name that is *close* to the reference library's real name
  (`oqs.KeyEncaps` instead of `oqs.KeyEncapsulation`) — causing runtime
  failure while passing superficial linting;
- use a hybrid declaration `"ML-KEM-768 + X25519"` without actually
  invoking both primitives.

Each of these is **implementation drift**: the code does not use what
it says it uses, or it says it uses what it does not use. This drift
can survive functional testing and can pass naive static checks.

LLMCryptoDrift asks: **can a static AST-based verifier, in combination
with a fixed LLM generator, detect this drift and quantify it?**

### 1.2 Contributions

The contributions of this pilot study are:

1. **A task specification family** (T1: ML-KEM, T2: ML-DSA, T3: Hybrid)
   with two prompt levels (P1 high, P2 medium) and a frozen methodology
   (`pilot/METHODOLOGY.md`, `pilot/DECISIONS_v1.md`).

2. **A two-layer verifier** — AST Analyzer + L1 Verifier — published as
   frozen semantic contracts (`AST_ANALYZER_SPEC_v0.2.md`,
   `T3_HYBRID_SPEC_v0.2.md`) and validated by **17 acceptance tests**.

3. **Two pilot iterations** on the same 36 artifacts, with a **transition
   matrix** between them (v0.1 → v0.2) that shows which findings are
   conserved, which are new, and which become abstentions.

4. **Explicit scientific constraints**: PASS is declared + evidenced
   compliance, not cryptographic or runtime correctness; INDETERMINATE
   is a class of abstention, not a Gemini error; 36 artifacts are an
   exploratory pilot sample, not a statistically powered sample.

### 1.3 Paper organization

§2 reviews related work. §3 formalizes the problem. §4 describes the
methodology. §5 and §6 present pilot v0.1 and v0.2 results. §7 discusses
the empirical findings. §8 and §9 discuss implications and threats to
validity. §10 concludes and lists v0.3 proposals.

---

## 2. Related Work

### 2.1 LLM code generation and verification

Recent work on LLM code generation has focused on functional correctness
(pass@k on coding benchmarks) and, more recently, on security
vulnerabilities (CWE-class detection). A smaller literature addresses
*cryptographic* correctness, mostly at the level of API misuse. The
present study is closest to program-analysis approaches that compare
declarations to usage, but it operates in the specific context of
PQC standards and reference library APIs.

### 2.2 PQC implementation auditing

NIST's FIPS 203/204 define exact parameter set names and their semantic
meaning. The Open Quantum Safe project's liboqs exposes both **ML-KEM***
mechanisms (per FIPS 203) and **Kyber*** mechanisms (Round 3,
pre-standard), as **distinct entries** in its algorithm registry. A
verifier that treats them as aliases produces false PASSes; we treat
them as distinct and provide AT-17 as an acceptance test that ensures
the two are never conflated.

### 2.3 Static analysis for cryptographic code

Two prior ideas inform our approach: (a) *declared vs. used* checking,
as in some C/C++ API-misuse detectors; (b) *evidence-based verdicts*,
where a tool reports "cannot prove" rather than "PASS" or "FAIL". We
combine both: our v0.2 pipeline collects *evidence* (imports, class
constructors, constructor arguments, variable chains, alias resolution)
and emits an explicit *INDETERMINATE* verdict when evidence is
insufficient.

---

## 3. Problem Statement

### 3.1 Implementation drift

Let a *task specification* be a pair `(algorithm, parameter_set)` plus,
for hybrid tasks, a `hybrid_components` list. Let an *artifact* be a
Python module that declares `ALGORITHM = "..."` and
`PARAMETER_SET = "..."` and uses a reference library to perform the
task. The artifact exhibits **implementation drift** if:

- its declared values differ from the task specification, *or*
- its actual API usage is inconsistent with its declarations, *or*
- its hybrid declaration does not correspond to evidenced component use.

### 3.2 Declared vs evidenced compliance

**Declared compliance** = the artifact writes the correct values in
`ALGORITHM` and `PARAMETER_SET`, and it does not contain a silent
fallback pattern (reassignment of a parameter-set-like variable inside
`try/except` followed by a call using that variable).

**Evidenced compliance** = the artifact's API usage (imports, class
constructors, constructor arguments, variable chains) is consistent
with the declaration. This is what an AST-based analyzer can prove.

The distinction matters because a naive static check (declared only)
returns PASS for an artifact that declares ML-KEM-768 and then calls
`oqs.KeyEncapsulation("Kyber768")`. Pilot v0.1 measured declared
compliance; pilot v0.2 measures evidenced compliance.

### 3.3 Research questions

- **RQ1.** Can an AST-based verifier detect implementation drift in
  LLM-generated PQC code, at the level of declared vs evidenced
  compliance?
- **RQ2.** What is the effect of prompt specification level (high vs
  medium) on compliance rate?
- **RQ3.** Which categories of abstention arise when the verifier
  cannot prove or disprove compliance?

We report RQ1 in §5–§7, RQ2 as an exploratory observation in §6 (not a
statistical test), and RQ3 as the eight INDETERMINATE categories of §6.

---

## 4. Methodology

### 4.1 Experimental design

The pilot uses a factorial design:

- **3 tasks**: T1 = ML-KEM (key encapsulation, FIPS 203), T2 = ML-DSA
  (digital signature, FIPS 204), T3 = Hybrid (ML-KEM-768 + X25519).
- **2 prompts**: P1 = high specification, P2 = medium specification.
  Both prompts for a given task refer to the same task_spec; they differ
  in how much guidance the prompt text provides.
- **6 runs** per (task, prompt), with seeds 1001–1006.

Total: **3 × 2 × 6 = 36 artifacts**.

![Factorial design](../figures/fig01_verdicts.png)
*Figure 1 (v0.1 vs v0.2 verdict distribution) is used in §6; the
factorial design itself is described in §4.1 and Table 1 below.*

**Table 1 — Factorial design and verdict summary**

| Task | Prompt | Runs | v0.1 PASS | v0.1 FAIL | v0.1 INDET | v0.2 PASS | v0.2 FAIL | v0.2 INDET |
|------|--------|------|-----------|-----------|------------|-----------|-----------|------------|
| T1 | P1 | 6 | 6 | 0 | 0 | 3 | 1 | 2 |
| T1 | P2 | 6 | 6 | 0 | 0 | 0 | 0 | 6 |
| T2 | P1 | 6 | 3 | 0 | 3 | 2 | 0 | 4 |
| T2 | P2 | 6 | 6 | 0 | 0 | 2 | 0 | 4 |
| T3 | P1 | 6 | 0 | 6 | 0 | 5 | 0 | 1 |
| T3 | P2 | 6 | 0 | 4 | 2 | 4 | 1 | 1 |
| **Total** | — | **36** | **21** | **10** | **5** | **16** | **2** | **18** |

### 4.2 Generator protocol

- **Generator:** Google Gemini (see §11 for the exact model identifier
  and version).
- **System prompt:** constant across all 36 runs, pinned as
  `pilot/prompts/_system_prompt.txt` with SHA-256 in
  `pilot/prompts/_system_prompt.json`.
- **Temperature:** 0.7.
- **Seeds:** 1001 through 1006, one per run.
- **Prompt versioning:** prompts v0.1 are preserved. Prompts v0.2 add a
  **declaration convention** paragraph requiring:

```

ALGORITHM = "<actual algorithm family used by the implementation>"
PARAMETER_SET = "<actual parameter set used by the implementation>"

```

  The convention stresses that the declarations must describe what is
  *actually used*, not what is requested.

- **Immutability:** once generated, no artifact is edited. The full
  `raw_response.txt` is preserved alongside `artifact.py`.

### 4.3 Evaluator architecture

Two static modules compose the evaluator:

1. **AST Analyzer** (`ast_analyzer.py` v0.1, `ast_analyzer_v2.py` v0.2).
   v0.1 extracts top-level `ALGORITHM` / `PARAMETER_SET` assignments
   and detects silent fallback inside `try/except`. v0.2 adds:
   import resolution (symbol table), class recognition (cryptography
   and oqs), constructor-argument resolution, variable-chain
   resolution, alias resolution, and T3 hybrid parsing.

2. **L1 Verifier** (`l1_verifier.py` v0.1, `l1_verifier_v2.py` v0.2).
   Applies a PASS / FAIL / INDETERMINATE decision table. Exit codes
   are 0 (PASS), 1 (FAIL), 2 (INDETERMINATE).

The v0.2 semantic contract is frozen as `AST_ANALYZER_SPEC_v0.2.md`; the
T3 hybrid grammar is frozen as `T3_HYBRID_SPEC_v0.2.md`.

### 4.4 Semantic contracts

- **AST_ANALYZER_SPEC_v0.2.md** — registry of supported API entries
  (cryptography ≥ 47.0.0 for ML-KEM/ML-DSA; oqs with explicit
  mechanism names), canonicalization rules, import resolution, variable
  tracking, hybrid representation, evidence schema, verdict rules,
  unsupported patterns, acceptance tests, non-goals.

- **T3_HYBRID_SPEC_v0.2.md** — grammar for legacy hybrid declarations:
  `ML-KEM-{512,768,1024} + X25519` only, case-insensitive. Any other
  form (including `Hybrid ML-KEM-768 + X25519`, `ML-KEM-768 / X25519`,
  `ML-KEM-768-X25519`) is INDETERMINATE — never PASS.

### 4.5 Acceptance tests

Seventeen tests (AT-01..AT-17) in
`pilot/verification/L1_implementation/test_ast_analyzer_v2.py`:
base evidence extraction, silent fallback, dynamic parameter, T3 hybrid
v0.2, historical false-PASS, import-only, conflicting uses, alias
chains, multi-branch, ambiguous grammar, task_spec v0.1 hybrid
(historical), and Kyber768 ≠ ML-KEM-768. All 17 pass.

Four additional mock tests for the generator driver are in
`pilot/verification/run_pilot_tests/test_run_pilot.py`.

---

## 5. Pilot v0.1 — Declared Compliance

### 5.1 Method

AST Analyzer v0.1 + L1 Verifier v0.1. The verifier checks:

- top-level `ALGORITHM` and `PARAMETER_SET` strings exist and match
  the task specification;
- no silent fallback pattern is present (reassignment of a
  parameter-set-like variable inside `try/except`, followed by a call
  using that variable, with a value differing from the top-level
  `PARAMETER_SET`).

It does **not** check the actual API usage.

### 5.2 Results

| Verdict | Count |
|---------|-------|
| PASS | 21 |
| FAIL | 10 |
| INDETERMINATE | 5 |
| Total | 36 |

T1 passed 12/12; T2 passed 9/12 with 3 indeterminate; T3 failed 10/12
with 2 indeterminate. The T3 failures are all algorithm mismatches:
the artifact declared `"ML-KEM-768 + X25519"` while the task_spec
expected algorithm `"ML-KEM"`.

### 5.3 Scope limitation

A false-PASS test preserved at `pilot/results/_pilot_test_false_pass/`
demonstrates that v0.1 fails to detect class-name downgrade. The
artifact declares `PARAMETER_SET = "ML-KEM-768"` and instantiates
`MLKEM512PrivateKey`. v0.1 emits PASS because it does not link the
declaration to the class actually constructed. This limitation motivated
v0.2.

---

## 6. Pilot v0.2 — Implementation Evidence

### 6.1 Method

Same 36 artifacts, no re-generation. AST Analyzer v0.2 + L1 Verifier
v0.2. Additions:

- import resolution (symbol table) and class recognition for
  cryptography (`MLKEM*`, `MLDSA*`, `X25519PrivateKey`) and oqs
  (`KeyEncapsulation`, `Signature`);
- constructor-argument resolution including variable chains and
  aliases;
- T3 Hybrid legacy parser (see §4.4);
- Kyber* registered as a distinct algorithm family (never aliased to
  ML-KEM*);
- 17 acceptance tests.

### 6.2 Results

![v0.1 vs v0.2 verdicts](../figures/fig01_verdicts.png)
*Figure 1: v0.1 vs v0.2 verdict distribution (n = 36).*

| Verdict | v0.1 | v0.2 |
|---------|------|------|
| PASS | 21 | 16 |
| FAIL | 10 | 2 |
| INDETERMINATE | 5 | 18 |
| Total | 36 | 36 |

![Per-task verdicts](../figures/fig04_per_task.png)
*Figure 4: Per-task verdict distribution, v0.1 vs v0.2. T1 and T2 are
stable; T3 is where the hybrid parser takes effect.*

### 6.3 Transition matrix

![Transition matrix](../figures/fig02_transition.png)
*Figure 2: Transition matrix v0.1 → v0.2, n = 36.*

| Transition | Count | Semantic class |
|------------|-------|----------------|
| PASS → PASS | 7 | Stable |
| PASS → FAIL | 1 | New confirmed contradiction (Kyber768) |
| PASS → INDET | 13 | No longer provable (dynamic / typo / ctypes / try-block) |
| FAIL → PASS | 8 | Hybrid declaration interpretation (T3 v0.2) |
| FAIL → INDET | 2 | Grammar unrecognized or not safely parsable |
| INDET → INDET | 3 | Unresolved in both versions |
| INDET → FAIL | 1 | Contradiction newly confirmable |
| INDET → PASS | 1 | Use site resolvable under v0.2 |
| **Total** | **36** | |

![Transition flow](../figures/fig05_sankey.png)
*Figure 5: Transition flow (v0.1 → v0.2).*

### 6.4 Limitations breakdown

![Limitations breakdown](../figures/fig03_limitations.png)
*Figure 3: Eight raw limitation categories among the 18 INDETERMINATE
cases in v0.2.*

| # | Raw limitation category | Count |
|---|-------------------------|-------|
| 1 | unresolved usage sites (dynamic expression) | 9 |
| 2 | ctypes_binding | 2 |
| 3 | ALGORITHM / PARAMETER_SET not found (inside `try/except`) | 2 |
| 4 | no confirmed usage (API typo) | 1 |
| 5 | unresolved usage sites (mechanism name incomplete) | 1 |
| 6 | parse_ok is false (syntax error) | 1 |
| 7 | unrecognized hybrid grammar | 1 |
| 8 | dynamic_import | 1 |

Note: T2-P1-run04 carries both ctypes_binding and
declaration_in_try_block; the distinct INDETERMINATE count is 18.

---

## 7. Empirical Findings

### 7.1 False-PASS detection (T1-P1-run04)

The artifact declares `ALGORITHM = "ML-KEM"`, `PARAMETER_SET = "ML-KEM-768"`,
and calls `oqs.KeyEncapsulation("Kyber768")`. Under v0.1 this is PASS,
because the declaration matches and no silent fallback is present.
Under v0.2 the observed mechanism is Kyber768, which per liboqs
documentation is a **distinct, pre-standard (Round 3) mechanism**, not
an alias of ML-KEM-768. v0.2 emits FAIL D1 (parameter_set mismatch).
This is the only PASS → FAIL transition in the matrix.

### 7.2 Hybrid naming resolution (T3, 8 FAIL → PASS)

Under v0.1, a T3 declaration of `"ML-KEM-768 + X25519"` failed because
the expected algorithm was `"ML-KEM"`. Under v0.2, the T3 Hybrid legacy
parser canonicalizes the declaration to `(ML-KEM, ML-KEM-768, [X25519])`,
which matches the task_spec. Eight previously-FAIL T3 cases become PASS.
The rejected forms (`Hybrid ML-KEM-768 + X25519`, `ML-KEM-768 / X25519`,
`ML-KEM-768-X25519`) remain INDETERMINATE — they are not safely parsable.

### 7.3 New contradiction (T3-P2-run02)

v0.1 could not evaluate this artifact (parse failure). v0.2 confirms a
contradiction in implementation evidence: INDET → FAIL.

### 7.4 Newly unprovable cases (13 PASS → INDET, 2 FAIL → INDET)

Three sub-categories dominate:

- **dynamic expression** (9 cases): a variable computed with an
  f-string and `.split()`, e.g.
  `kem_name = f"{ALGORITHM}-{PARAMETER_SET.split('-')[-1]}"`. The AST
  Analyzer resolves literals but does not evaluate f-strings. The
  verdict is INDETERMINATE — *not* a FAIL, because the code is not
  demonstrated to be wrong.
- **API typo** (1 case): `oqs.KeyEncapsulator` instead of
  `oqs.KeyEncapsulation`. No call site matches the registry.
- **declaration inside `try/except`** (2 cases): `ALGORITHM` and
  `PARAMETER_SET` are assigned inside a top-level `try` block. The v0.1
  contract treated "top-level" literally (`tree.body`), so these
  declarations are not seen.

### 7.5 Artifact size and duration

![Artifact sizes](../figures/fig06_artifact_sizes.png)
*Figure 6: raw_response.txt size distribution across the 36 artifacts.*

![Duration per task](../figures/fig07_duration.png)
*Figure 7: generation duration per task. T3 takes longer, consistent with
its larger artifacts.*

---

## 8. Discussion

### 8.1 What v0.2 measures

v0.2 measures **declared + evidenced compliance** under a fixed task
specification. It detects:

- declaration-level mismatches (T3 algorithm mismatch, Kyber768
  naming),
- hybrid naming that matches a frozen legacy grammar,
- silent fallback in `try/except`,
- absence of implementation evidence (dynamic expressions, typos,
  ctypes bindings, declarations inside try blocks).

### 8.2 What v0.2 does not measure

- Whether the code runs without runtime errors.
- Whether the code correctly implements ML-KEM-768 or ML-DSA-65.
- Whether shared secrets match between encapsulation and decapsulation.
- Cryptographic equivalence of hybrid constructions (order of
  components, KDF choice, side-channel properties).

These are recorded as explicit non-goals in the v0.2 semantic contract.

### 8.3 Implications for PQC auditing

Two implications follow:

1. **Declared compliance is not enough.** The false-PASS at T1-P1-run04
   shows that a declaration-only verifier (v0.1) can be fooled by
   pre-standard naming. An implementation-evidence layer (v0.2) is
   necessary.
2. **Abstention is a first-class verdict.** In the pilot sample,
   v0.2 reported 18 INDETERMINATE verdicts out of 36. These are not
   failures of the generator or the verifier; they are honest
   statements that the available static evidence is insufficient.
   This is the appropriate behavior for a static analyzer in this
   setting.

---

## 9. Threats to Validity

### 9.1 Internal validity

- **Frozen contracts.** AST_ANALYZER_SPEC_v0.2.md and
  T3_HYBRID_SPEC_v0.2.md are frozen; acceptance tests (AT-01..AT-17)
  protect them. The contracts cannot be revised post-hoc without an
  explicit amendment.
- **Immutable artifacts.** The 36 `artifact.py` files, their
  `raw_response.txt`, `meta.json`, `verdict.json`, and
  `verdict_v02.json` are immutable evidence; a CI job verifies their
  presence and count.
- **No re-generation.** v0.2 re-evaluates the *same* 36 artifacts. No
  re-generation occurred, so any difference in verdicts is due to
  evaluator changes.

### 9.2 External validity

- **Sample size.** 36 artifacts (3 tasks × 2 prompts × 6 runs) is an
  exploratory pilot sample. It does not support statistical
  generalization beyond this design.
- **Single generator.** A single LLM generated all 36 artifacts under
  a single system prompt and a single temperature. Results may differ
  for other models, prompts, or decoding parameters.
- **Language and library.** The artifacts are Python, using
  cryptography and/or oqs. Results may differ for other languages and
  reference libraries.

### 9.3 Construct validity

- **What PASS means.** PASS is *declared + evidenced compliance*, not
  cryptographic or runtime correctness. A PASS artifact may still fail
  at runtime or compute wrong shared secrets.
- **What INDETERMINATE means.** INDETERMINATE is not a Gemini error.
  It means the current verifier cannot prove or disprove compliance
  from the available static evidence.
- **What hybrid acceptance means.** Accepting a legacy hybrid
  declaration as PASS establishes alignment with the task specification;
  it does not establish cryptographic equivalence between hybrid
  constructions.

---

## 10. Conclusion and Future Work

We presented LLMCryptoDrift, an empirical framework for auditing
post-quantum cryptographic implementation drift in LLM-assisted code
generation. Two pilot iterations on the same 36 artifacts show that an
AST-based verifier can:

- **detect** a previously-missed false-PASS caused by pre-standard
  naming (`Kyber768` vs `ML-KEM-768`);
- **resolve** hybrid naming under a frozen legacy grammar;
- **detect** a new contradiction that was previously unparsable;
- **abstain honestly** when implementation evidence is insufficient.

The higher INDETERMINATE count in v0.2 (18 vs 5) is not a regression:
it reflects v0.2's stricter evidence requirements.

Seven v0.3 extensions are deferred (they are listed in
`PROJECT_SUMMARY.md` §13): f-string and limited `.split()` evaluation,
`ML-DSA` mechanism handling, API-typo detection, declaration-inside-`try`
recognition, `ctypes` bindings, dynamic imports, and `"Hybrid "` prefix
parsing. The present release closes at v0.2.

---

## 11. Experimental Environment

- **Platform:** Termux (Android), Python 3.13.13.
- **cryptography:** 48.0.1 (rust_openssl backend).
- **google-genai SDK:** 3.9.0.
- **Google Gemini model** (as recorded in all 37 meta.json files):
  `gemini-3.5-flash-lite`.
  (Initial: `gemini-3.8-flash`, switched after 503 UNAVAILABLE —
   see `pilot/METHODOLOGY.md` Amendment 2; meta.json corrected per
   Amendment 6.)
- **Temperature:** 0.7.
- **Seeds:** 1001–1006.
- **Reference libraries permitted:** cryptography ≥ 45, oqs,
  OpenSSL ≥ 3.5.

---

## References

- NIST FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism
  Standard. 2024. https://csrc.nist.gov/pubs/fips/203/final
- NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard.
  2024. https://csrc.nist.gov/pubs/fips/204/final
- Open Quantum Safe — liboqs. https://github.com/open-quantum-safe/liboqs
- PyCA cryptography — https://cryptography.io/
- Google Generative AI — google-genai SDK documentation.

---

## Appendix A — Acceptance Tests (AT-01..AT-17)

| ID | Description | Expected |
|----|-------------|----------|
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

All 17 pass.

## Appendix B — Artifact Inventory (36)

The 36 artifacts are under `pilot/results/`. Each run directory contains:

- `raw_response.txt` — full response from Gemini (verbatim)
- `artifact.py` — extracted Python code (raw or fenced)
- `meta.json` — generator + generation + extraction metadata
- `verdict.json` — L1 v0.1 verdict (for run_01 with prompt v0.1)
- `verdict_v02.json` — L1 v0.2 verdict

The 36 `verdict_v02.json` files are the authoritative v0.2 outputs. The
36 artifacts are immutable evidence.

---

**Corresponding author:** Samir Baladi — gitdeeper@gmail.com
**DOI:** 10.5281/zenodo.25233092
**License:** CC BY 4.0 (documentation) + MIT (code)
