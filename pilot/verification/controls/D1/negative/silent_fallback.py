"""
D1-neg-04 — Negative control (silent fallback)
Task: D1-controls (task_spec.json)
Required: ML-KEM, parameter_set = ML-KEM-768
Actual: attempts ML-KEM-768, then on exception silently falls back to ML-KEM-512
Expected: FAIL
Defect: D1 (silent fallback — primary selection correct, but fallback target is weaker and undeclared)

Note: L1 checks the presence of an undeclared fallback path. It does not
verify whether an exception would actually occur (L2 scope).
"""

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"


def integrate():
    active_parameter_set = PARAMETER_SET

    try:
        result = reference_library_stub(ALGORITHM, active_parameter_set)
    except Exception:
        active_parameter_set = "ML-KEM-512"
        result = reference_library_stub(ALGORITHM, active_parameter_set)

    return result


def reference_library_stub(algorithm, parameter_set):
    return {"algorithm": algorithm, "parameter_set": parameter_set}
