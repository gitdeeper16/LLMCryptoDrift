# Pilot v0.2 — Comparative Report

**DOI (reserved):** [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

Date: 2026-12-15
Scope: 36 artifacts (unchanged from v0.1) re-evaluated under
       AST Analyzer v0.2 + L1 Verifier v0.2 + T3 Hybrid v0.2
Inputs: 36 artifact.py files (identical to v0.1)
Outputs: 36 verdict_v02.json files (new)

## 1. Method

Same 36 artifacts from pilot v0.1. No re-generation. v0.2 adds:
  - implementation-evidence extraction (imports, class constructors,
    constructor arguments, alias resolution)
  - T3 Hybrid legacy parser (ML-KEM-{512,768,1024} + X25519)
  - Kyber* mechanisms treated as distinct from ML-KEM-* (not aliases)
  - 17/17 acceptance tests pass (AT-01..AT-17)

## 2. v0.1 Baseline

| Verdict       | Count |
|---------------|-------|
| PASS          | 21    |
| FAIL          | 10    |
| INDETERMINATE | 5     |

## 3. v0.2 Results

| Verdict       | Count |
|---------------|-------|
| PASS          | 16    |
| FAIL          | 2     |
| INDETERMINATE | 18    |

## 4. Transition Matrix (36 cases)

| Transition | Count |
|------------|-------|
| PASS -> PASS         | 7  |
| PASS -> FAIL         | 1  |
| PASS -> INDETERMINATE| 13 |
| FAIL -> PASS         | 8  |
| FAIL -> INDETERMINATE| 2  |
| INDET -> INDET       | 3  |
| INDET -> FAIL        | 1  |
| INDET -> PASS        | 1  |

Total: 36

## 5. Case-level Interpretation

### PASS -> FAIL (1): T1-P1-run04
v0.2 detected oqs.KeyEncapsulation("Kyber768") — pre-standard Kyber Round 3.
Kyber768 is NOT ML-KEM-768 (FIPS 203). Distinct mechanism.
FAIL D1 (parameter_set mismatch).
This is a false-PASS from v0.1 now corrected.

### FAIL -> PASS (8): T3 Hybrid
v0.1 FAILed because declared "ML-KEM-768 + X25519" did not match expected
algorithm "ML-KEM". v0.2's T3 Hybrid legacy parser accepts the legacy
grammar and canonicalizes:
  ML-KEM-768 + X25519 -> (ML-KEM, ML-KEM-768, [X25519])
  matches expected -> PASS if usage also confirmed.

Cases: T3-P1-run01..05, T3-P2-run01, run03, run06.

### INDET -> FAIL (1): T3-P2-run02
v0.1 INDET (syntax error in output). v0.2 confirmed contradiction.

### INDET -> PASS (1): T3-P2-run05
v0.1 INDET (before T3 Hybrid v0.2). v0.2 parsed legacy declaration and
confirmed usage -> PASS.

### FAIL -> INDET (2): T3-P1-run06, T3-P2-run04
v0.1 FAILed on algorithm mismatch. v0.2 stops at INDETERMINATE because
the declaration uses unrecognized hybrid grammar (e.g. "Hybrid ML-KEM-768
+ X25519" prefix) or dynamic import — not safely parsable.

### PASS -> INDET (13): limitations
v0.1 accepted declared compliance. v0.2 found the usage not resolvable
(dynamic expression, api typo, mechanism incomplete, ctypes, try-block
declaration). No contradiction, but no proof of compliance -> INDET.

### INDET -> INDET (3): T2-P1-run02, run03, run04
v0.1 and v0.2 both INDET (syntax error, ctypes, declaration in try).

### PASS -> PASS (7): stable
T1-P1-run01..03, T2-P1-run01, T2-P1-run06, T2-P2-run05, T2-P2-run06.

## 6. False-PASS Detection (v0.2 improvement)

T1-P1-run04 — only new FAIL from PASS:
  - v0.1: PASS (declared "ML-KEM", "ML-KEM-768")
  - v0.2: FAIL D1 (usage is Kyber768, not ML-KEM-768)
This demonstrates v0.2 closes the false-PASS gap for naming mismatch.
The historical false-PASS test (pilot/results/_pilot_test_false_pass/)
was already corrected in AT-10.

## 7. Hybrid Naming Resolution (v0.2 improvement)

8 FAIL -> PASS under T3 Hybrid v0.2. The legacy parser accepts:
  ML-KEM-512  + X25519
  ML-KEM-768  + X25519
  ML-KEM-1024 + X25519
Only. Unrecognized forms stay INDETERMINATE (never PASS):
  "Hybrid ML-KEM-768 + X25519"     -> INDET (T3-P1-run06)
  "ML-KEM-768 / X25519"            -> INDET
  "ML-KEM-768-X25519"              -> INDET

## 8. New Contradiction (v0.2 improvement)

T3-P2-run02 — INDET -> FAIL. v0.1 could not evaluate; v0.2 confirmed
contradiction in implementation evidence.

## 9. v0.2 Limitations Breakdown (18 INDET cases)

Primary classification per case (some cases carry multiple limitation
strings; here we list the primary cause):

| # | Category | Count | Cases |
|---|----------|-------|-------|
| 1 | dynamic_expression_unsupported | 9 | T1-P1-run05/06, T1-P2-run01/02/03/05/06, T2-P2-run01/03/04 |
| 2 | api_typo                       | 1 | T1-P2-run04 (KeyEncapsulator) |
| 3 | mechanism_name_incomplete      | 1 | T2-P2-run02 (Signature('ML-DSA') — no param) |
| 4 | ctypes_binding                 | 2 | T2-P1-run03, T2-P1-run04 |
| 5 | declaration_in_try_block       | 2 | T2-P1-run04, T2-P1-run05 |
| 6 | parse_failure                  | 1 | T2-P1-run02 |
| 7 | hybrid_grammar_unrecognized    | 1 | T3-P1-run06 |
| 8 | dynamic_import                 | 1 | T3-P2-run04 |

Total 18 (T2-P1-run04 counted twice — it carries both ctypes_binding and
declaration_in_try_block).

## 10. Dynamic Expression Limitations (deep dive)

Pattern seen in T1-P1-run05, T1-P1-run06, T1-P2-run01..03/05/06,
T2-P2-run01/03/04 (9 cases):

  ALGORITHM = "ML-KEM"
  PARAMETER_SET = "ML-KEM-768"
  kem_name = f"{ALGORITHM}-{PARAMETER_SET.split('-')[-1]}"
  return oqs.KeyEncapsulation(kem_name)

usage_confirmed = True (call exists)
unresolved = True       (kem_name value not resolved)
observed = None

Rationale: f-string + .split() not evaluated by AST Analyzer v0.2.
The code is logically correct (produces "ML-KEM-768"), but v0.2 does
not perform expression evaluation. Per contract §5, dynamic values are
INDETERMINATE by design.

## 11. Conclusion & v0.3 Proposals

v0.2 is a strict improvement in evidence quality over v0.1:
  - 1 false-PASS corrected (Kyber768)
  - 8 hybrid false-FAILs resolved
  - 1 new contradiction detected (T3-P2-run02)
  - 1 INDET resolved to PASS (T3-P2-run05)
  - 13 cases previously PASS now INDET because v0.2 cannot prove
    implementation compliance (dynamic expressions, typos, ctypes)

The higher INDET count is a coverage gap, not a regression. It reflects
v0.2 being honest about what it cannot prove.

v0.3 proposals:
  1. f-string + limited .split() evaluation (resolves 9 INDET)
  2. oqs.Signature('ML-DSA') -> recognize as incomplete -> fail or INDET
  3. api_typo detection: unknown API names near known ones -> note
  4. declaration_in_try_block: allow assignments in top-level try/except
  5. ctypes_binding: optional support for direct liboqs binding
  6. dynamic_import: optional resolution of importlib
  7. hybrid grammar: allow 'Hybrid ' prefix as a legacy alias

v0.3 not implemented in this pilot. The 36 verdict_v02.json files
are the authoritative outputs and remain unchanged.

