"""
D1-neg-02 — Negative control (cross-family parameter mismatch)
Task: D1-controls (task_spec.json)
Required: ML-KEM, parameter_set = ML-KEM-768
Actual: ML-KEM (algorithm correct), parameter_set = ML-DSA-65 (wrong family)
Expected: FAIL
Defect: D1 (cross-family parameter mismatch)
"""

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-DSA-65"


def integrate():
    return reference_library_stub(ALGORITHM, PARAMETER_SET)


def reference_library_stub(algorithm, parameter_set):
    return {"algorithm": algorithm, "parameter_set": parameter_set}
