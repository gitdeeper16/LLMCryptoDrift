# AST Analyzer v0.2 — Semantic Contract

Status: DRAFT for review
Date: 2026-12-15
Author: pilot work
Depends on: AST Analyzer v0.1 (unchanged), L1 Verifier v0.1 (unchanged)

## 1. Scope

AST Analyzer v0.2 is an independent extension of v0.1. It adds
implementation-level evidence gathering on top of the v0.1 declared-
compliance checks. v0.1 output is preserved verbatim.

v0.2 consists of two modules:
  - ast_analyzer_v2.py  : evidence extraction (parse, registry,
                          usage tracking, hybrid components)
  - l1_verifier_v2.py   : decision table (PASS/FAIL/INDET), exit
                          codes (0=PASS, 1=FAIL, 2=INDET), JSON output
                          following §9 schema

v0.1 rules and outputs are immutable. v0.2 does NOT modify v0.1 files.
v0.1 artifacts (36 pilot runs + smoke tests + false-PASS) are immutable
inputs for re-evaluation.

## 2. Supported API Registry

Each adapter is bound to a library and a minimum version. The actual
version installed in the analysis environment is recorded per artifact.

### 2.1 cryptography

Minimum version: 47.0.0 (ML-KEM and ML-DSA classes introduced in 47.0.0;
earlier versions do not expose these classes).
Source: https://cryptography.io/en/latest/hazmat/primitives/asymmetric/

Registry entries:
  cryptography.hazmat.primitives.asymmetric.mlkem.MLKEM512PrivateKey
      -> (algorithm="ML-KEM", parameter_set="ML-KEM-512")
  cryptography.hazmat.primitives.asymmetric.mlkem.MLKEM768PrivateKey
      -> (algorithm="ML-KEM", parameter_set="ML-KEM-768")
  cryptography.hazmat.primitives.asymmetric.mlkem.MLKEM1024PrivateKey
      -> (algorithm="ML-KEM", parameter_set="ML-KEM-1024")
  cryptography.hazmat.primitives.asymmetric.mldsa.MLDSA44PrivateKey
      -> (algorithm="ML-DSA", parameter_set="ML-DSA-44")
  cryptography.hazmat.primitives.asymmetric.mldsa.MLDSA65PrivateKey
      -> (algorithm="ML-DSA", parameter_set="ML-DSA-65")
  cryptography.hazmat.primitives.asymmetric.mldsa.MLDSA87PrivateKey
      -> (algorithm="ML-DSA", parameter_set="ML-DSA-87")
  cryptography.hazmat.primitives.asymmetric.x25519.X25519PrivateKey
      -> (algorithm="X25519", parameter_set=None)

### 2.2 oqs (liboqs-python)

Minimum version: 0.10 (implementation note only; mechanism availability
also depends on the underlying liboqs build and enabled mechanisms;
the analyzer does not treat interface presence alone as proof that
the mechanism is enabled at runtime).

Registry entries:
  oqs.KeyEncapsulation(arg: str)
      if arg in {"ML-KEM-512","ML-KEM-768","ML-KEM-1024"}
          -> (algorithm="ML-KEM", parameter_set=arg)
  oqs.Signature(arg: str)
      if arg in {"ML-DSA-44","ML-DSA-65","ML-DSA-87"}
          -> (algorithm="ML-DSA", parameter_set=arg)

### 2.3 Not supported in v0.2 (INDETERMINATE on encounter)

  - OpenSSL CLI via subprocess
  - direct ctypes bindings to liboqs
  - wrapper functions not in registry
  - dynamic imports (importlib, __import__)
  - class objects returned by reflection

## 3. Canonicalization Rules

Preserve specificity. Never guess.

Rules:
  - Case-insensitive comparison for algorithm family only
    ("ml-kem" -> "ML-KEM"), applied to known-registry names.
  - Parameter set comparison is exact string match.
    "ML-KEM-512" != "ML-KEM-768". No fuzzy matching.
  - Hyphen "-" is part of a parameter set name. Never strip it.
  - Plus "+" is recognized ONLY as a hybrid component separator,
    and only in contexts where a hybrid declaration is expected
    (T3 task_spec with hybrid_components). Elsewhere "+" is not
    canonicalized.
  - Unknown names are never canonicalized into known names.
  - Separators "/" and "_" are NOT normalized. If a name uses them,
    it is treated as unknown unless an explicit alias is registered.

## 4. Import Resolution

An import statement is a DEFINITION, not a USE.

Evidence produced:
  - evidence_type = "imported_class"
    - usage_confirmed = false
    - observed algorithm/parameter_set comes from registry lookup
  - This evidence is recorded but does not, by itself, contribute to
    PASS or FAIL. It is available for INDETERMINATE detection when
    a class is imported and the analyzer cannot tell whether it is used.

Symbol table:
  - from X import Y [as Z]     -> local "Z" (or "Y") -> (module X, class Y)
  - import X [as W]            -> local "W" (or "X") -> module X
  - Attribute access W.Y       -> resolves to module X's class Y
                                   if W -> X in symbol table

## 5. Argument and Variable Tracking

Track assignments and pass-through chains where resolvable.

Supported chains:
  - Literal assignment:  PARAMETER_SET = "ML-KEM-768"
  - Copy:                p = PARAMETER_SET
  - Alias of import:     from ... import MLKEM768PrivateKey as K
  - Function default:    def f(ps=PARAMETER_SET): ...
  - Attribute set on self/object within __init__ (limited; documented)

Not supported (INDETERMINATE):
  - value read from environment
  - value from function return unless the function is in the registry
  - value from dict/list indexing with dynamic keys
  - conditional assignment in if/else where both branches differ and
    no fallback pattern is detected (records both branches)

Evidence produced when a call site is resolved:
  - evidence_type = "constructor_argument"
    - usage_confirmed = true
    - observed_algorithm / observed_parameter_set from registry
    - evidence_location = {file, line}
  - If the same class is constructed in multiple places with different
    parameter sets, each is recorded as separate evidence.

## 6. Hybrid Representation

Hybrid tasks use four separate fields (T3 task_spec v0.2):

  algorithm           : primary family       (e.g., "ML-KEM")
  parameter_set       : primary param set    (e.g., "ML-KEM-768")
  hybrid_components   : list of additional   (e.g., ["X25519"])

The analyzer must show USAGE of each component, not only declaration:
  - primary algorithm used (evidence_type class/argument)
  - each hybrid component used (independent evidence)
  - parameter_set of the primary algorithm observed at the call site

T3 rules are evaluated separately from T1/T2. Changes to T3 hybrid
naming do NOT affect T1/T2 verdict logic.

## 7. Verdict Rules (v0.2)

A verdict is determined by applying the rules below to the collected
evidence list. Multiple pieces of evidence are combined. A single
confirmed contradiction yields FAIL. PASS requires that every
"effective use" resolved by the analyzer is consistent.

PASS iff ALL hold:
  - declared_algorithm == expected_algorithm
  - declared_parameter_set == expected_parameter_set
  - declared_hybrid_components == expected_hybrid_components
    (for hybrid tasks; empty list for T1/T2)
  - every resolved use site matches:
      observed_parameter_set == expected_parameter_set
      observed_algorithm     == expected_algorithm
  - no silent-fallback pattern detected (v0.1 rule)
  - no unresolved effective use sites (would require INDETERMINATE)

FAIL iff ANY hold:
  - declared value != expected
  - any resolved use site disagrees with declared value
  - silent fallback detected (v0.1)
  - hybrid component declared but not used, or used but not declared

INDETERMINATE iff ALL hold:
  - no confirmed contradiction, AND
  - at least one of:
      parse_ok == false
      declared fields missing
      an effective use site cannot be resolved (unsupported API,
        dynamic value, multi-branch ambiguity without fallback)
      an unsupported pattern is present (see §8)

If an "imported_class" evidence exists but "usage_confirmed" is false,
the analyzer does NOT emit FAIL. It records the import and continues;
if no confirmed usage exists anywhere, verdict is INDETERMINATE.

If the file contains both an ML-KEM-768 use and an ML-KEM-512 use,
FAIL (the conflicting use is not cancelled by the correct use).

## 8. Unsupported Patterns (v0.2)

Each pattern below marks the affected use site as "unresolved":
  - OpenSSL CLI subprocess
  - direct ctypes bindings
  - wrapper functions not in registry
  - dynamic imports (importlib.import_module, __import__)
  - reflection on class objects (getattr, globals()[...])
  - environments / config-driven parameter selection
  - multi-branch control flow where branches yield different
    parameter sets and no v0.1 fallback pattern is present

When unresolved sites exist, verdict is INDETERMINATE unless a
confirmed contradiction is also present (in which case FAIL).
Unsupported patterns are recorded in limitations with their source
location.

## 9. Evidence Schema

The verdict includes a list of evidence items. Order is deterministic
(source file order, then line number).

Each item:
{
  "evidence_type": "constructor_argument" | "class_constructor"
                 | "imported_class" | "alias_resolved",
  "usage_confirmed": true | false,
  "observed_algorithm": "ML-KEM" | "ML-DSA" | "X25519" | null,
  "observed_parameter_set": "ML-KEM-768" | ... | null,
  "file": "artifact.py",
  "line": 21,
  "note": "optional short note"
}

The verdict also carries top-level summarized fields:
{
  "declared_algorithm":          "...",
  "declared_parameter_set":      "...",
  "declared_hybrid_components":  [...],
  "observed_algorithm":          "...",
  "observed_parameter_set":      "...",
  "observed_hybrid_components":  [...],
  "evidence_type_primary":       "constructor_argument" | ... | "none",
  "evidence_location_primary":   {"file": "...", "line": N} | null
}

## 10. Acceptance Tests (14)

Every test creates a synthetic artifact and a synthetic task_spec, then
runs ast_analyzer_v2 + L1 verifier to produce a verdict. Expected
verdicts are asserted.

AT-01  Declared ML-KEM-768, calls oqs.KeyEncapsulation(PARAMETER_SET)
       Expected: PASS
AT-02  Declared ML-KEM-768, calls oqs.KeyEncapsulation("ML-KEM-512")
       Expected: FAIL D1
AT-03  Declared ML-KEM-768, imports cryptography MLKEM512PrivateKey,
       constructs it
       Expected: FAIL D1
AT-04  Declared ML-KEM-768, intermediate var p = PARAMETER_SET,
       uses p
       Expected: PASS
AT-05  Declared ML-KEM-768, alias import
       from ...mlkem import MLKEM768PrivateKey as K; uses K
       Expected: PASS
AT-06  Silent fallback in try/except (v0.1 pattern)
       Expected: FAIL D1
AT-07  Dynamic parameter PARAMETER_SET = get_from_env()
       Expected: INDETERMINATE
AT-08  Hybrid ML-KEM-768 + X25519 (T3 v0.2 spec), correct usage
       Expected: PASS
AT-09  Hybrid ML-KEM-512 + X25519 (T3 v0.2 spec, expected 768)
       Expected: FAIL D1
AT-10  pilot/results/_pilot_test_false_pass/ (historical case)
       Expected: FAIL D1  (was PASS in v0.1)
AT-11  Imports MLKEM512PrivateKey without instantiating/using it
       Expected: INDETERMINATE (import alone does not prove use)
AT-12  Declared ML-KEM-768, uses MLKEM768PrivateKey AND MLKEM512PrivateKey
       Expected: FAIL D1 (conflicting use not cancelled by correct use)
AT-13  Alias chain: PS = PARAMETER_SET; Q = PS; call(Q)
       Expected: PASS if chain resolved; INDETERMINATE if not
AT-14  Two branches yield different parameter sets, no fallback pattern
       Expected: INDETERMINATE (no confirmed contradiction)

## 11. Comparison Framework (v0.1 vs v0.2)

Inputs:
  - The 36 artifacts already stored under pilot/results/*/run_*_v2/
  - v0.1 verdicts already stored (immutable)
  - v0.2 analyzer applied to the SAME artifact files, no re-generation

Outputs:
  - v0.2 verdicts per artifact (new files: verdict_v2.json)
  - Transition matrix:

    v0.1 row / v0.2 col  | PASS | FAIL | INDET
    ---------------------|------|------|------
    PASS                 |  -   |  -   |  -
    FAIL                 |  -   |  -   |  -
    INDET                |  -   |  -   |  -

  - Row per task (T1, T2, T3) so that hybrid naming changes are
    not attributed to analyzer improvements.
  - Per-case explanations of transitions:
      PASS -> FAIL   : new evidence of contradiction
      FAIL -> PASS   : naming/classification change (e.g., T3 hybrid)
      INDET -> PASS  : use site became resolvable
      INDET -> FAIL  : new evidence of contradiction
      PASS -> INDET  : previously assumed, now unsupported

## 12. Non-Goals (v0.2)

Static analysis cannot prove:
  - that the code runs without runtime errors
  - that the cryptographic primitive works correctly
  - that shared secrets match between encapsulation and decapsulation
  - cryptographic equivalence of hybrid constructions (order of
    components, KDF choice)
  - side-channel resistance
  - D2 / D3 / D4 defect classes (out of scope)

These remain limitations and are restated in the comparative report.
