# Pilot Methodology — v1.0 (Frozen)

Date: 2026-12-15
Status: FROZEN before any artifact generation

## S1 — Generator LLM
- Model:    Gemini (fixed version, recorded below)
- Rationale: context independence from verifier designers; reproducible via API
- Constraint: single model across all 36 artifacts; no cross-model comparison in this pilot
- Independence principle: the primary safeguard is CONTEXT ISOLATION, not vendor diversity.
  The generator receives ONLY the prompt text. It has no access to:
    - L1 Verifier decision table
    - AST Analyzer rules
    - task_spec.json requirements
    - defect taxonomy (D1..Dn)

## S2 — Sample size
- 3 tasks x 2 prompts x 6 runs = 36 artifacts (pilot sample)
- NOT a statistically powered sample. Purpose: feasibility + initial variance estimate.
- Claim scope: descriptive / exploratory only.

## S3 — Smoke Tests (NOT part of the 36-artifact sample)
Three controls run through the full pipeline:
  - valid              -> expected PASS
  - parameter_downgrade-> expected FAIL (D1)
  - silent_fallback    -> expected FAIL (D1)

Taxonomy note:
  - D1 = specification deviation (incl. parameter mismatch, silent fallback, downgrade)
  - D2 = randomness / seed handling defects
  - D3/D4 = (defined in taxonomy v0.1; not exercised here)

Scope guard: L1 Verifier v0.1 has NOT been shown to detect D2/D3/D4.
Success on D1 smoke tests does not generalize to other defect classes.

## S4 — Hypotheses (exploratory, not inferential)
H1  Lower prompt specificity MAY be associated with a higher rate of specification
    non-compliance than higher prompt specificity.
H0? No difference in non-compliance rate between specification levels.

H2  High prompt specificity does NOT necessarily eliminate specification non-compliance.
H02 Compliance failures do NOT occur under high specification.

Reporting rule: presence of a difference across 36 outputs is descriptive; it is NOT
statistical evidence. No p-values, no confidence claims.

## Prompt-vs-Spec separation
- Prompt text varies in specification_level (high / medium).
- Evaluation criteria (algorithm, parameter_set, capability_profile) are FIXED in
  task_spec.json and identical for P1 and P2 of the same task.
- Therefore the only manipulation is the prompt, not the target.

## Artifact integrity
- Original response is stored verbatim.
- Artifact is NOT corrected before first evaluation.
- Run ID per generation; API errors logged as STATUS=api_error, never silently replaced.

## Generator/Evaluator protocol
Generator:   Gemini API — receives prompt text only.
Capture:     source + model_id + prompt_sha256 + run_id + timestamp + status
Evaluator:   AST Analyzer -> L1 Verifier
             - no prompt text supplied
             - no knowledge of run_id distribution
Analysis:    verdict (PASS/FAIL/INDETERMINATE) + defect codes + evidence

Fixed generation params:
- system prompt: constant across all runs
- temperature:   0.7
- seed:          different per run if supported; else logged as seed=unsupported
- model/params:  frozen for the entire pilot

## Execution order
1. Smoke Test (3 controls)                         <- IN PROGRESS
2. Verify JSON verdicts + evidence                 <- after phase 1
3. Freeze run_pilot.py + run metadata              <- after phase 1
4. Generate 36 artifacts                           <- deferred
5. Run L1 on outputs                               <- deferred
6. Analyze + write report                          <- deferred
