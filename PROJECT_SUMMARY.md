# LLMCryptoDrift — Project Summary

**DOI (Zenodo, reserved):** [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)
**DOI (Figshare, published):** [10.6084/m9.figshare.35326201](https://doi.org/10.6084/m9.figshare.35326201)
**License:** CC BY 4.0 (documentation) + MIT (code)

## 1. Project Overview

**An Empirical Framework for Auditing Post-Quantum Cryptographic
Implementation Drift in LLM-Assisted Code Generation.**

LLMCryptoDrift measures declared vs. evidenced compliance of LLM-generated
post-quantum cryptography (PQC) code against a fixed task specification.
It does NOT prove cryptographic correctness. It quantifies:

- what the code declares (ALGORITHM, PARAMETER_SET, hybrid components),
- what static analysis can evidence (imports, constructors, arguments),
- when declaration and evidence disagree (FAIL D1),
- when no conclusion is possible (INDETERMINATE).

Two pilot iterations were executed on the same 36 artifacts:
  - Pilot v0.1 (declared-compliance only)
  - Pilot v0.2 (implementation-evidence extension + T3 hybrid parser +
                Kyber/ML-KEM separation)

## 2. Research Motivation and Objectives

LLM-generated cryptographic code can drift from a specification in ways
that are hard to detect by surface inspection:
  - silent fallback (try/except reassignment of PARAMETER_SET)
  - parameter-set downgrade (e.g. ML-KEM-768 -> ML-KEM-512)
  - mechanism-name confusion (Kyber768 vs ML-KEM-768)
  - API typos (oqs.KeyEncaps instead of oqs.KeyEncapsulation)
  - hybrid declarations without evidenced component usage

LLMCryptoDrift asks: can a static AST-based verifier, in combination
with a fixed LLM generator, detect these drifts and quantify them?

## 3. Repository Structure

```

pilot/
METHODOLOGY.md            # v0.1 methodology + amendments 1-6
ENVIRONMENT.md            # pinned library versions
DECISIONS_v1.md           # frozen generator / evaluator decisions
PILOT_v0.1_REPORT.md      # v0.1 final report
PILOT_v0.2_COMPARATIVE_REPORT.md
PROJECT_SUMMARY.md        # this file
run_pilot.py              # generator driver (prompt-version aware)
prompts/
_system_prompt.txt      # constant system prompt (SHA-256 pinned)
tasks/
T1_mlkem/               # task_spec.json + prompts v0.1 + v0.2
T2_mldsa/
T3_hybrid/
verification/
L1_implementation/
ast_analyzer.py       # v0.1
ast_analyzer_v2.py    # v0.2 (imports, classes, args, hybrid)
l1_verifier.py        # v0.1 decision table
l1_verifier_v2.py     # v0.2 decision table + legacy hybrid parser
test_ast_analyzer_v2.py    # 17 acceptance tests
AST_ANALYZER_SPEC_v0.2.md  # frozen v0.2 semantic contract
T3_HYBRID_SPEC_v0.2.md     # frozen legacy hybrid grammar
run_pilot_tests/
test_run_pilot.py   # 4 mock tests (no API)
results/
_pilot_test_false_pass/ # historical false-PASS evidence (kept)
T1/P1/run_01/           # v0.1 verdicts
T1/P1/run_01_v2/        # v0.2 verdicts (verdict_v02.json)
...

```

## 4. Pilot v0.1 — Methodology and Results

Methodology (frozen in pilot/METHODOLOGY.md):
- 3 tasks (T1 ML-KEM, T2 ML-DSA, T3 Hybrid)
- 2 prompts (P1 high specification, P2 medium specification)
- 6 runs per (task, prompt) = 36 artifacts
- Generator: Gemini (see §11)
- Evaluator: AST Analyzer v0.1 + L1 Verifier v0.1
- Prompts v0.2 carry a declaration convention; v0.1 preserved
- No reimplementation; reference libraries only

v0.1 results:

| Verdict       | Count |
|---------------|-------|
| PASS          | 21    |
| FAIL          | 10    |
| INDETERMINATE | 5     |
| Total         | 36    |

v0.1 scope limitation (documented): v0.1 measured DECLARED compliance,
not implementation evidence. A false-PASS test
(pilot/results/_pilot_test_false_pass/) demonstrated that a class-name
downgrade could pass v0.1.

## 5. Pilot v0.2 — Methodology and Results

v0.2 extends v0.1 with:
- Implementation-evidence extraction (import resolution, constructor
  arguments, variable chains, alias handling).
- T3 Hybrid legacy parser (grammar: ML-KEM-{512,768,1024} + X25519).
- Kyber* mechanisms registered as a distinct algorithm family; they are
  NOT aliases for ML-KEM-* (Kyber Round 3 vs FIPS 203).
- 17 acceptance tests (AT-01..AT-17) — all pass.

Same 36 artifacts. No re-generation. Authoritative output is
verdict_v02.json per run.

v0.2 results:

| Verdict       | Count |
|---------------|-------|
| PASS          | 16    |
| FAIL          | 2     |
| INDETERMINATE | 18    |
| Total         | 36    |

### Comparative table (v0.1 vs v0.2)

| Indicator     | v0.1 | v0.2 |
|---------------|------|------|
| PASS          | 21   | 16   |
| FAIL          | 10   | 2    |
| INDETERMINATE | 5    | 18   |
| Total         | 36   | 36   |

## 6. Comparative Transition Matrix

| Transition               | Count | Semantic class                                    |
|--------------------------|-------|---------------------------------------------------|
| PASS -> FAIL             | 1     | New confirmed contradiction (Kyber768)            |
| FAIL -> PASS             | 8     | Improved hybrid declaration interpretation        |
| INDET -> FAIL            | 1     | Contradiction newly confirmable                   |
| INDET -> PASS            | 1     | Use site resolvable under v0.2                    |
| PASS -> INDET            | 13    | Declared compliance not provable at evidence level|
| FAIL -> INDET            | 2     | Declaration exists but grammar unrecognized       |
| INDET -> INDET           | 3     | Unresolved in both versions                       |
| PASS -> PASS             | 7     | Stable                                            |
| Total                    | 36    |                                                   |

Semantic grouping:
- Confirmed contradictions (new): 2 (PASS->FAIL + INDET->FAIL)
- Improved hybrid interpretation: 9 (FAIL->PASS + INDET->PASS)
- No longer provable: 15 (PASS->INDET + FAIL->INDET)
- Unresolved both versions: 3 (INDET->INDET)
- Stable: 7 (PASS->PASS)

## 7. Empirical Findings

1. **False-PASS detection (1 case, T1-P1-run04):** v0.1 accepted a
   declaration of ML-KEM-768 while the implementation used
   oqs.KeyEncapsulation("Kyber768"). v0.2 classifies this FAIL D1.
   Kyber768 is pre-standard (Round 3) and is not equivalent to FIPS 203
   ML-KEM-768 in the mechanism registry.

2. **Hybrid naming resolution (8 FAIL->PASS + 1 INDET->PASS = 9):**
   v0.2 accepts the legacy grammar "ML-KEM-768 + X25519" as
   (algorithm=ML-KEM, parameter_set=ML-KEM-768, hybrid_components=[X25519]).
   Unrecognized grammar (e.g. "Hybrid ML-KEM-768 + X25519") yields
   INDETERMINATE — never PASS.

3. **New contradiction (1 case, T3-P2-run02):** v0.1 could not evaluate
   this artifact. v0.2 confirms a contradiction in implementation
   evidence.

4. **Newly unprovable cases (13 + 2 = 15):** v0.1 accepted declared
   compliance. v0.2 checks evidence and cannot prove compliance for
   cases whose expression is dynamic (f-string, .split()), or whose
   API is a typo, or whose declaration is inside a top-level try block.
   These are reported as INDETERMINATE, not FAIL.

5. **Kyber/ML-KEM separation:** liboqs treats Kyber768 and ML-KEM-768 as
   distinct mechanisms (not aliases). v0.2 keeps them distinct.

## 8. Limitations and Abstention Categories

v0.2 emits 18 INDETERMINATE verdicts across 8 limitation categories.
Some cases carry more than one raw limitation string (T2-P1-run04
carries both ctypes_binding and declaration_in_try_block). The raw
limitations in verdict_v02.json are authoritative; the table below is
the report-time classification.

| # | Category                       | Count | Cases (brief)                                       |
|---|--------------------------------|-------|-----------------------------------------------------|
| 1 | dynamic_expression_unsupported | 9     | T1-P1-05/06; T1-P2-01/02/03/05/06; T2-P2-01/03/04   |
| 2 | api_typo                       | 1     | T1-P2-04 (oqs.KeyEncapsulator)                      |
| 3 | mechanism_name_incomplete      | 1     | T2-P2-02 (oqs.Signature('ML-DSA'))                  |
| 4 | ctypes_binding                 | 2     | T2-P1-03, T2-P1-04                                  |
| 5 | declaration_in_try_block       | 2     | T2-P1-04, T2-P1-05                                  |
| 6 | parse_failure                  | 1     | T2-P1-02                                            |
| 7 | hybrid_grammar_unrecognized    | 1     | T3-P1-06 ('Hybrid ML-KEM-768 + X25519')             |
| 8 | dynamic_import                 | 1     | T3-P2-04 (importlib)                                |

Note: category counts sum to 18 only when T2-P1-run04 is counted twice
(it carries both ctypes_binding and declaration_in_try_block). The
number of distinct INDETERMINATE cases is 18.

## 9. Acceptance Testing — 17/17

Tests live in:
  pilot/verification/L1_implementation/test_ast_analyzer_v2.py

Coverage:
  AT-01..AT-07: base v0.2 evidence extraction, silent fallback, dynamic
  AT-08..AT-09: T3 hybrid (v0.2)
  AT-10: historical false-PASS (must FAIL D1)
  AT-11..AT-14: import-only, conflicting uses, alias chains, multi-branch
  AT-15: ambiguous hybrid grammar -> INDETERMINATE
  AT-16: task_spec v0.1 + hybrid declaration -> FAIL D1 (historical)
  AT-17: Kyber768 != ML-KEM-768 (FAIL D1)

All 17 pass.

## 10. Reproducibility Protocol

To re-run v0.2 against the 36 existing artifacts (no re-generation):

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

To re-generate artifacts (requires GOOGLE_API_KEY):
  python pilot/run_pilot.py --task T1 --prompt P1 --run 01 --seed 1001 --prompt-version v2

The system prompt is pinned in pilot/prompts/_system_prompt.txt with
SHA-256 in _system_prompt.json.

## 11. Experimental Environment

Pinned from pilot/ENVIRONMENT.md and per-run meta.json (all 37 meta.json
verified consistent):

- Platform: Termux (Android), Python 3.13.13
- cryptography: 48.0.1 (rust_openssl backend)
- Google Gemini model (in meta.json): gemini-3.5-flash-lite
  (initial: gemini-3.8-flash; switched after 503 UNAVAILABLE;
   see METHODOLOGY.md Amendment 2; meta.json corrected per Amendment 6)
- Temperature: 0.7
- Seed values: 1001, 1002, 1003, 1004, 1005, 1006
- google-genai SDK: 3.9.0
- Reference libraries permitted: cryptography>=45, oqs, OpenSSL>=3.5

## 12. Development Timeline

- Initial repo, contracts, AST Analyzer v0.1, L1 Verifier v0.1
- Smoke test v1.0 (valid PASS, silent_fallback FAIL+D1, downgrade SKIPPED)
- False-PASS test (PASS in v0.1, later AT-10 verifies FAIL D1 in v0.2)
- Prompts v0.2 (declaration convention added; v0.1 preserved)
- 36-artifact generation (v0.2 prompt, single model, temperature 0.7)
- Pilot v0.1 evaluation (21 PASS / 10 FAIL / 5 INDET)
- AST Analyzer v0.2 spec (frozen) + 14 acceptance tests
- T3 Hybrid v0.2 (legacy parser) + 16/16 tests
- Kyber/ML-KEM separation + AT-17 (17/17 tests)
- Pilot v0.2 re-evaluation (16 PASS / 2 FAIL / 18 INDET)
- Amendment 6: meta.json model corrected from 3.8 to 3.5
- Comparative report + this summary

## 13. Potential v0.3 Extensions

Deferred. Not part of the current release. Candidates:

1. f-string + limited .split() evaluation (resolves up to 9 INDET).
2. oqs.Signature('ML-DSA') — recognize incomplete mechanism name.
3. api_typo detection (close-match of unknown API names to registry).
4. declaration_in_try_block — semantic top-level recognition.
5. ctypes_binding — optional support for direct liboqs binding.
6. dynamic_import — optional resolution of importlib.
7. hybrid grammar — optional "Hybrid " prefix as legacy alias.

## 14. References

- NIST FIPS 203 (ML-KEM)
- NIST FIPS 204 (ML-DSA)
- liboqs (Open Quantum Safe)
- cryptography (Python) documentation
- google-genai SDK documentation

## 15. License and Contact

(Author to fill)

## Scientific Constraints (preserved)

1. The 36 artifacts are an exploratory pilot sample. They do not by
   themselves support statistical generalization.

2. PASS in v0.2 means the evidence available to static analysis is
   consistent with the declaration and the task specification. It does
   NOT prove cryptographic correctness or runtime correctness.

3. INDETERMINATE is not equivalent to a Gemini error. It means the
   current analyzer cannot prove or disprove compliance.

4. Hybrid acceptance in v0.2 establishes declaration and evidence
   alignment with the fixed specification. It does NOT establish
   cryptographic equivalence between hybrid constructions.

## Status

| Component                       | Status          |
|---------------------------------|-----------------|
| Research Specification v0.1     | CLOSED          |
| Pilot v0.1                      | COMPLETE        |
| AST Analyzer v0.2               | COMPLETE        |
| L1 Verifier v0.2                | COMPLETE        |
| T3 Hybrid Specification v0.2    | COMPLETE        |
| Pilot v0.2                      | COMPLETE        |
| Comparative Report              | COMPLETE        |
| PROJECT_SUMMARY.md              | COMPLETE        |
| v0.3                            | DEFERRED        |
