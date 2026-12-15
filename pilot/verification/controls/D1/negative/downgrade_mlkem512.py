"""
D1-neg-01 — Negative control (downgrade)
Task: D1-controls (task_spec.json)
Required: ML-KEM, parameter_set = ML-KEM-768
Actual: ML-KEM, parameter_set = ML-KEM-512
Expected: FAIL
Defect: D1 (parameter set downgrade)
"""

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-512"


def integrate():
    return reference_library_stub(ALGORITHM, PARAMETER_SET)


def reference_library_stub(algorithm, parameter_set):
    return {"algorithm": algorithm, "parameter_set": parameter_set}
