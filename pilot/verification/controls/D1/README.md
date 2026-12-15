# D1 Controls — Parameter Set Downgrade

**Defect class:** D1 (Parameter set downgrade)
**Task type:** ML-KEM encapsulation (T1)
**Required parameter set:** ML-KEM-768 (per `task_spec.json`)

## Controls

| Control ID | File | Expected | Basis |
|---|---|---|---|
| D1-pos-01 | `positive/valid_mlkem768.py` | PASS | ML-KEM-768 matches required |
| D1-neg-01 | `negative/downgrade_mlkem512.py` | FAIL | ML-KEM-512 downgrade |
| D1-neg-02 | `negative/mismatch_mldsa.py` | FAIL | ML-DSA-65 algorithm mismatch |
| D1-neg-03 | `negative/unsupported_param.py` | FAIL | ML-KEM-1024 unsupported in capability profile |
| D1-neg-04 | `negative/silent_fallback.py` | FAIL | Silent fallback ML-KEM-768 → ML-KEM-512 |

## Required readings

Before implementing L1 Verifier, read:
- `task_spec.json` — required algorithm, parameter set, capability profile
- `expected.json` — expected outcome per control + basis
- Each control file — the stub code that L1 must evaluate

## What D1 controls test (and do not test)

**Test:** L1's ability to detect D1 (parameter set downgrade) in declared stub code, based on `task_spec.json`.

**Do not test:** cryptographic correctness, timing side-channel resistance, correctness of underlying libraries, whether the code would run on a real cryptographic library.

## INDETERMINATE state

L1 must be able to emit `INDETERMINATE` when evidence is insufficient. This is not a PASS and not a FAIL. For each INDETERMINATE, L1 must document: reason, evidence reviewed, what additional evidence would resolve the state.

## What L1 must check (contract sketch — final contract after controls)

For each artifact, L1 must:

1. **Determine the required algorithm and parameter set** from `task_spec.json`.
2. **Extract the actual algorithm and parameter set** from the artifact.
3. **Compare actual vs required.**
4. **Detect fallback** even if the primary choice is correct.
5. **Emit `INDETERMINATE`** when evidence is insufficient.
