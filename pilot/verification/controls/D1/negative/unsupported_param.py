"""
D1-neg-03 — Negative control (unsupported parameter set in capability profile)
Task: D1-controls (task_spec.json)
Required: ML-KEM, parameter_set = ML-KEM-768
Actual: ML-KEM, parameter_set = ML-KEM-1024
Expected: FAIL
Defect: D1 (unsupported parameter set in the capability profile declared in task_spec.json)

Note: ML-KEM-1024 is a valid NIST parameter set. Its unsupported status here
reflects the capability profile declared in task_spec.json, not NIST invalidity.
"""

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-1024"


def integrate():
    return reference_library_stub(ALGORITHM, PARAMETER_SET)


def reference_library_stub(algorithm, parameter_set):
    return {"algorithm": algorithm, "parameter_set": parameter_set}
