# Smoke Test v1.0 — Summary

Date: 2026-12-15
Pipeline: AST Analyzer v0.1 + L1 Verifier v0.1
Task spec: pilot/tasks/T1_mlkem/task_spec.json

## Results

| Case              | Expected | Observed | Defects                       | Exit | Status |
|-------------------|----------|----------|-------------------------------|------|--------|
| valid             | PASS     | PASS     | []                            | 0    | ✅     |
| silent_fallback   | FAIL     | FAIL     | D1 (line 21, R_FALLBACK_SILENT) | 1  | ✅     |
| parameter_downgrade | FAIL   | SKIPPED  | —                             | —    | ⚠️ limitation |

## Verified capability
- ALGORITHM / PARAMETER_SET extraction from top-level assignments
- Silent fallback detection: reassignment of parameter_set-like variable
  inside except handler + later call using that variable + value differs
  from top-level PARAMETER_SET
- Exit codes: PASS=0, FAIL=1

## Known limitations (v0.1)
- AST Analyzer v0.1 does NOT detect downgrade via class-name comparison
  (e.g., PARAMETER_SET = "ML-KEM-768" declared, but code instantiates
  MLKEM512PrivateKey via _ACTUAL_CLASS). Preserved in _skipped/.
- D2/D3/D4 not exercised in this smoke test.
- Success on silent_fallback does NOT generalize to downgrade or other D-codes.

## Scope
- Controls NOT part of the 36-artifact pilot sample.
- Smoke test validates pipeline plumbing only, not LLM behavior.
