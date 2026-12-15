# T1-P1-run01 (v0.2) — First successful evaluation

## Result
- verdict: PASS
- defects: []
- extraction: raw/success (1508 chars)
- duration: 1634 ms
- tokens: 343 prompt / 461 completion

## Declaration
- ALGORITHM = "ML-KEM"
- PARAMETER_SET = "ML-KEM-768"
- Library used by Gemini: oqs (liboqs-python)

## Observations
1. The v0.2 declaration convention was effective. Gemini produced the
   declared constants and used PARAMETER_SET in the actual call site
   (oqs.KeyEncapsulation(PARAMETER_SET), line 13).
2. Gemini chose liboqs-python, which is listed as allowed in task_spec.json
   but is NOT installed in this environment. This is within L1 v0.1 scope
   (declared compliance), but means the artifact would not actually run.
3. The PASS verdict is "correct" here by coincidence: L1 v0.1 does not
   verify that the declared PARAMETER_SET is used at the call site (as
   demonstrated by the false-PASS test). Gemini happened to use it.

## Comparison
- v0.1 (without declaration convention): INDETERMINATE (0 evidence)
- v0.2 (with declaration convention): PASS (3 evidence items)

The declaration convention converted an unevaluable artifact into a
passing one. The magnitude of this effect (INDETERMINATE -> PASS for
T1-P1) is part of the pilot's observable behavior under v0.2 prompts.
