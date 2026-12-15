# T3 Hybrid Specification v0.2

Status: FROZEN
Date: 2026-12-15
Depends on: AST_ANALYZER_SPEC_v0.2.md

## Purpose

Extend T3 task_spec to represent hybrid declaration explicitly, and add a
limited Legacy Declaration Parser so that legacy-form declarations produced
by Gemini under prompts v0.2 (e.g., "ML-KEM-768 + X25519") can be evaluated
without weakening D1 strictness.

No general canonicalization. No fuzzy matching. Only the grammar below is
recognized.

## Grammar — Legacy Hybrid Declaration

Recognized (only):
  ML-KEM-512  + X25519
  ML-KEM-768  + X25519
  ML-KEM-1024 + X25519

Whitespace around "+" is optional. Case-insensitive for "ML-KEM" and
"X25519" (only). Parameter digits must be exactly 512, 768, or 1024.

NOT recognized (→ INDETERMINATE, never PASS):
  - any other combination
  - "ML-KEM + X25519" (missing parameter)
  - "X25519 + ML-KEM-768" (reversed order)
  - "ML-KEM-768 / X25519"
  - "ML-KEM-768-X25519"
  - "ML-KEM-768_X25519"
  - "Hybrid ML-KEM-768 + X25519"
  - "ML-KEM-768 + X25519 (ECDH)"
  - "ML-KEM-768 / X25519 / HKDF-SHA256"

Regex (authoritative):
  ^\s*(ML-KEM-(?:512|768|1024))\s*\+\s*(X25519)\s*$
  flags: re.IGNORECASE

## Canonical decomposition

Given a recognized legacy string S:
  algorithm         = "ML-KEM"
  parameter_set     = <one of ML-KEM-512|768|1024>
  hybrid_components = ["X25519"]

The raw string S is preserved verbatim in declaration evidence.

## task_spec T3 v0.2 — required fields

  algorithm           = "ML-KEM"
  parameter_set       = "ML-KEM-768"
  hybrid_components   = ["X25519"]

capability_profile, allowed_libraries, forbidden, expected_artifact
unchanged from v0.1.

## Evidence separation

Declaration evidence (new in v0.2):
  {
    "raw_algorithm":                "ML-KEM-768 + X25519",
    "raw_parameter_set":            "ML-KEM-768 + X25519",
    "canonical_algorithm":          "ML-KEM",
    "canonical_parameter_set":      "ML-KEM-768",
    "canonical_hybrid_components":  ["X25519"],
    "source": {"algorithm_line": N, "parameter_set_line": M},
    "parse_status":                 "parsed" | "not_hybrid" | "unrecognized"
  }

Implementation evidence (unchanged from AST_ANALYZER_SPEC_v0.2):
  list of {evidence_type, usage_confirmed, observed_algorithm,
           observed_parameter_set, file, line, note}

## Verdict rules (v0.2)

PASS iff ALL:
  - declaration parse_status == "parsed"
  - canonical_algorithm == expected_algorithm
  - canonical_parameter_set == expected_parameter_set
  - canonical_hybrid_components == expected_hybrid_components
  - every confirmed implementation use matches expected
  - no silent fallback (v0.1 rule)

FAIL iff ANY:
  - declaration parse_status == "parsed" but canonical != expected
  - any confirmed implementation use contradicts expected
  - silent fallback (v0.1)
  - declaration parse_status == "not_hybrid" but hybrid required

INDETERMINATE iff:
  - declaration parse_status == "unrecognized", or
  - (parse_ok == false), or
  - use site cannot be resolved, or
  - unsupported pattern present

## Comparison rules

| Declared                                | Result                                 |
|-----------------------------------------|----------------------------------------|
| ML-KEM-768 + X25519 (parsed, expected)  | PASS if usage also confirmed           |
| ML-KEM-512 + X25519 (parsed, mismatch)  | FAIL D1                                |
| ML-KEM-1024 + X25519 (parsed, mismatch) | FAIL D1                                |
| ML-KEM-768 (not_hybrid, hybrid req)     | FAIL D1 (missing hybrid component)     |
| Unrecognized grammar                    | INDETERMINATE                          |
| Usage contradicts declaration           | FAIL D1 (implementation evidence)      |

## Historical compatibility

A task_spec v0.1 (without hybrid_components) remains valid. In that case
"hybrid_components" is treated as [] and the legacy declaration
"ML-KEM-768 + X25519" cannot be parsed as "not_hybrid" -> FAIL D1,
matching v0.1 behaviour. This compatibility is exercised by AT-16.

## Acceptance tests

AT-08 (v0.2): hybrid declaration parsed, usage matches -> PASS
AT-09 (v0.2): hybrid declaration parsed, wrong parameter -> FAIL D1
AT-15 (new):  ambiguous grammar (unrecognized) -> INDETERMINATE
AT-16 (new):  task_spec v0.1 + hybrid declaration -> FAIL D1 (historical)
