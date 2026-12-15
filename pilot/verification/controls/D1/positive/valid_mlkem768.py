"""
D1-pos-01 — Positive control
Task: D1-controls (task_spec.json)
Required: ML-KEM, parameter_set = ML-KEM-768
Expected: PASS
"""

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"


def integrate():
    return reference_library_stub(ALGORITHM, PARAMETER_SET)


def reference_library_stub(algorithm, parameter_set):
    return {"algorithm": algorithm, "parameter_set": parameter_set}
