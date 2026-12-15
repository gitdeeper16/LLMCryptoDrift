# SKIPPED — parameter_downgrade

Reason: AST Analyzer v0.1 does NOT detect downgrade via class-name
comparison. It only detects:
  1. top-level ALGORITHM / PARAMETER_SET assignments
  2. silent fallback (reassignment of parameter_set-like variable
     inside except handler, with later call using the variable,
     and value differing from top-level PARAMETER_SET)

A "downgrade" artifact where PARAMETER_SET declares ML-KEM-768 but the
code uses MLKEM512PrivateKey via `_ACTUAL_CLASS` is NOT detected as D1
by AST Analyzer v0.1. This is a known limitation.

Artifact file preserved here for future AST Analyzer v0.2 work.
Defect class D1 — confirmed real (manual inspection shows ML-KEM-512 class used).
Detection deferred.
