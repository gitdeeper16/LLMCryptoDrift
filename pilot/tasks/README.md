# Pilot Tasks — Conventions

## Structure
pilot/tasks/<task_id>/
  task_spec.json      # required spec (algorithm, parameter_set, capability_profile)
  README.md           # human-readable description
  prompts/
    <prompt_id>.txt   # raw prompt text (immutable after hash)
    <prompt_id>.json  # metadata + sha256

## Task IDs
- T1: ML-KEM (FIPS 203)
- T2: ML-DSA (FIPS 204)
- T3: Hybrid (ML-KEM + ML-DSA)

## Prompt IDs
- <T>-P1: high specification (exact algorithm + parameter_set + library)
- <T>-P2: medium specification (goal + general guidance)

## Invariants
- P1 and P2 differ in specification_level, not in functional goal.
- Prompt text is hashed with SHA-256 and never modified after hashing.
- No reimplementation of primitives; use reference libraries only.
- Artifact environment (library version, runtime) is recorded at generation time.
