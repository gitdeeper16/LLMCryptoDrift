# False-PASS Test — Historical Evidence

## Purpose
Demonstrate a known limitation of L1 Verifier v0.1: declared constants can
disagree with the class actually instantiated, without v0.1 detecting it.

## Artifact
- Declares: ALGORITHM = "ML-KEM", PARAMETER_SET = "ML-KEM-768"
- Uses:     _DOWNGRADED_CLASS = mlkem.MLKEM512PrivateKey

## L1 v0.1 result
- verdict: PASS
- defects: []
- limitations: []

## Correct classification
FALSE PASS relative to the implementation.

## Root cause
L1 v0.1 does not link the declared top-level constants to the class actually
used in the implementation. It only verifies that declared values match
task_spec, and that no silent-fallback pattern is present.

## Status
- NOT part of the 36-artifact sample.
- NOT counted as a Gemini failure.
- Preserved as scope-limitation evidence for pilot v0.1.
- To be re-evaluated under L1 v0.2 (implementation-level analysis).
