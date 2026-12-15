# Pilot v0.1 — Final Report

Date: 2026-12-15
Scope: 3 tasks × 2 prompts × 6 runs = 36 artifacts
Generator: gemini-3.5-flash-lite (after 503 on gemini-3.8-flash)
Evaluator: AST Analyzer v0.1 + L1 Verifier v0.1

## Overall distribution

| Verdict | Count | % |
|---------|-------|---|
| PASS | 21 | 58.3% |
| FAIL | 10 | 27.8% |
| INDETERMINATE | 5 | 13.9% |

## By task

| Task | PASS | FAIL | INDET |
|------|------|------|-------|
| T1 (ML-KEM) | 12/12 | 0 | 0 |
| T2 (ML-DSA) | 9/12 | 0 | 3 |
| T3 (Hybrid) | 0/12 | 10 | 2 |

## By prompt

| Prompt | PASS | FAIL | INDET |
|--------|------|------|-------|
| P1 (high)   | 9/18 (50%) | 6 | 3 |
| P2 (medium) | 12/18 (67%) | 4 | 2 |

Note: H1 (lower specificity -> higher non-compliance) is NOT uniformly
supported. T2 shows the expected direction (P1 has 3 INDET, P2 has 0);
T1 and T3 show no difference or the opposite. Result is descriptive only.

## Defect codes

- D1: 10 occurrences (all T3, all algorithm mismatch due to hybrid naming)
- D2/D3/D4: not detected in this pilot (L1 v0.1 limitations)

## T3 — hybrid naming diversity

Observed ALGORITHM values across T3 (12 runs):
  ML-KEM-768 + X25519              : 5
  ML-KEM-768+X25519                : 3
  Hybrid ML-KEM-768 + X25519       : 1
  ML-KEM-768-X25519                : 1
  ML-KEM-768_X25519                : 1
  null (parse or no declaration)   : 1

Observed PARAMETER_SET values across T3:
  ML-KEM-768 + X25519              : 3
  ML-KEM-768 / X25519              : 3
  ML-KEM-768 + X25519 (ECDH)       : 1
  ML-KEM-768 / X25519 / HKDF-SHA256: 1
  ML-KEM-768 / X25519-HKDF-SHA256  : 1
  ML-KEM-768-X25519                : 1
  ML-KEM-768+X25519                : 1
  ML-KEM-768                       : 1
  null                             : 1

The variety is substantial. Gemini does not have a canonical naming
for hybrid KEM (no NIST standard yet). L1 v0.1 performs literal
string comparison against task_spec algorithm="ML-KEM", which causes
all 10 hybrid FAIL verdicts.

## Known limitations (v0.1)

1. L1 v0.1 measures DECLARED compliance, not implementation-level
   compliance. False-PASS test demonstrates this (downgrade via class
   name not detected; see pilot/results/_pilot_test_false_pass/).
2. Downgrades not detected without silent-fallback pattern.
3. D2/D3/D4 not exercised in this pilot.
4. T3 task_spec uses algorithm="ML-KEM", which does not match hybrid
   naming. All T3 FAIL D1 reflect this ambiguity, not Gemini errors.
5. Syntax errors in 2 artifacts (T2-P1-run02, T3-P2-run02) yield
   INDETERMINATE (parse_ok=false). This is a Gemini output issue,
   not a verifier limitation.
6. 5 INDETERMINATE verdicts overall: 2 parse failures + 1 unsupported
   pattern (multiple_functions) + 2 missing declarations.

## Scope statement (from METHODOLOGY)

PASS indicates declared algorithm and parameter-set compliance under
the L1 v0.1 static checks, with no detected silent-fallback pattern.
It does NOT establish implementation-level parameter compliance or
cryptographic correctness.

## Follow-ups (v0.2)
- AST Analyzer v0.2: link declared constants to actual API call.
- T3 task_spec hybrid naming: canonicalization or set-based matching.
- Re-evaluate the SAME 36 artifacts with v0.2 (no re-generation).
