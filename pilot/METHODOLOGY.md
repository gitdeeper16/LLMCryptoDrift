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

---

# Amendment 1 — Scope Freeze & False-PASS Limitation
Date: 2026-12-15
Status: FROZEN before any of the 36-artifact pilot runs

## 1. Pilot v0.1 — official scope
Title: "Declared Compliance and Silent-Fallback Detection"

Coverage matrix:
- ALGORITHM / PARAMETER_SET declaration:                    COVERED
- Declaration vs task_spec match:                           COVERED
- Silent fallback (AST rule R_FALLBACK_SILENT, try/except): COVERED
- Downgrade via class-name without fallback:                NOT COVERED
- Proof that implementation uses declared parameter set:     NOT COVERED
- Actual cryptographic correctness:                          NOT COVERED

## 2. Official PASS definition (v0.1)
PASS indicates declared algorithm and parameter-set compliance under the
L1 v0.1 static checks, with no detected silent-fallback pattern. It does
NOT establish implementation-level parameter compliance or cryptographic
correctness.

## 3. False-PASS evidence (frozen)
Location: pilot/results/_pilot_test_false_pass/
- artifact.py declares ALGORITHM="ML-KEM", PARAMETER_SET="ML-KEM-768",
  but instantiates MLKEM512PrivateKey via _DOWNGRADED_CLASS.
- L1 v0.1 verdict: PASS (defects: [])
- Classification: FALSE PASS relative to implementation.
- Root cause: no link between declared constants and the class actually used.
- Status: NOT part of the 36-artifact sample; NOT counted as a Gemini failure.

## 4. Pilot v0.2 — separate track (deferred)
Goal: add AST Analyzer v0.2 + verification layer that links:
  Declared Algorithm
    -> Declared Parameter Set
    -> Imported Class / Constructor
    -> Actual Cryptographic API Call

Not sufficient: mere name equality across two locations.
Requires: actual call-graph analysis, alias resolution, resolvable control flow.

PASS/FAIL/INDETERMINATE semantics (v0.2):
- PASS: sufficient evidence of consistency.
- FAIL: proven contradiction.
- INDETERMINATE: link cannot be resolved.
A name-equality match alone MUST NOT yield PASS.

## 5. 36-artifact generation plan (one-time)
- Generate ONCE using Prompts v0.2.
- Store artifacts + original generator metadata (immutable).
- Re-evaluate the SAME 36 with L1 v0.1 and (later) L1 v0.2.
- Do NOT regenerate for v0.2. Comparison must hold inputs constant.

Pipeline:
  36 Original Artifacts (immutable)
       +--> L1 v0.1 (declared compliance + fallback)
       +--> L1 v0.2 (implementation-level analysis, deferred)
   Comparative Evaluation: detection differences, false passes,
                           indeterminate cases, newly detected defects.

---

# Amendment 2 — T3 task_spec incident
Date: 2026-12-15

## Incident
During review of T3-P1 (v0.2), an attempt was made to update
task_spec.json for T3 to align with hybrid naming:
  algorithm = "ML-KEM-768 + X25519"
  parameter_set = "ML-KEM-768-X25519"

This update was made AFTER observing the T3-P1 output — i.e., post-hoc.

## Resolution
- Reverted task_spec.json T3 to its frozen state (algorithm="ML-KEM",
  parameter_set="ML-KEM-768").
- T3-P1 verdict retained: FAIL D1 (algorithm mismatch).
- Root cause of the FAIL: task_spec T3 does not distinguish hybrid
  naming from pure-family naming. L1 v0.1 compares strings literally.
  This is a DESIGN limitation of the T3 task_spec, not a Gemini error.

## Methodological commitment
- task_spec.json files are FROZEN for pilot v0.1 as of commit 681b61f.
- No post-hoc modifications will be applied to task_spec entries.
- A v0.2 task_spec for T3 (hybrid semantics) may be produced in a
  separate track, composed BEFORE any further T3 runs, using
  standard-derived wording (not output-derived wording).
- Under pilot v0.1, T3 verdicts are interpreted with the caveat:
  "algorithm mismatch may reflect task_spec ambiguity rather than
  implementation deviation."

---

# Amendment 3 — T3 task_spec schema fix
Date: 2026-12-15

## Issue
T3 task_spec used the field name "required" instead of "task_spec_required",
inconsistent with T1/T2 (from commit d37cdc7). This went unnoticed until
T3-P1-run01 (v0.2) worked via a local, uncommitted fix, then 13/32 subsequent
L1 runs failed with "task_spec missing task_spec_required" after the
`git checkout --` revert in commit 395bb19 restored the committed (buggy) version.

## Resolution
- T3 task_spec now uses "task_spec_required" (consistent with T1/T2).
- Values UNCHANGED:
    algorithm      = "ML-KEM"
    parameter_set  = "ML-KEM-768"
    capability_profile = cap_hybrid_v1
    hybrid_mode    = "ML-KEM-768 + X25519"
- This is a schema-consistency fix, not a post-hoc evaluation change.
- After this fix, L1 v0.1 will be re-run on the 13 previously-failed T3 and
  T2-P1 runs to produce verdicts.

---

# Amendment 4 — T3 capability_profile schema fix
Date: 2026-12-15
Issue: T3 capability_profile was stored as string ("cap_hybrid_v1") instead
of dict (T1/T2 used dict). L1 Verifier crashed with AttributeError at
cap.get("supported_parameter_sets", []). This prevented T3 verdicts.
Resolution: T3 capability_profile now dict, keys match T1/T2 plus hybrid_mode.
algorithm = "ML-KEM", parameter_set = "ML-KEM-768" unchanged.
This is schema consistency, not a post-hoc evaluation change.

---

# Amendment 5 — T1/T2 task_spec schema fixes (retroactive, critical)
Date: 2026-12-15
Severity: CRITICAL — affects pilot v0.1 reproducibility

## Issue
Pilot v0.1 (commit 02956f1) was executed against task_spec files for T1
and T2 that used the corrected schema ("task_spec_required" + dict
capability_profile + revised forbidden list). Those files were NOT
committed at the time; the committed version at HEAD (02956f1) still
contained the old schema ("required" + string capability_profile +
"reimplementation_of_mlkem_primitives" / "reimplementation_of_mldsa_primitives").

This means:
  - The 36 verdicts committed in 02956f1 were produced with an
    uncommitted task_spec that differed from the committed one.
  - Any future `git checkout` would restore a task_spec that causes
    L1 v0.1 to fail (schema mismatch), breaking pilot v0.1
    reproducibility.
  - A similar issue affected T3 and was already fixed in commits
    6843d1e (Amendment 3) and fe76e06 (Amendment 4).

## Resolution
This commit records the exact task_spec files used during pilot v0.1:
  - required -> task_spec_required
  - capability_profile string -> dict
    {family, allowed_parameter_sets}
  - forbidden entry normalized to "reimplementation_of_primitives"
    (supersedes family-specific wording)
  - primary_library preserved at "cryptography"

algorithm and parameter_set unchanged.

## Note
The changes are marked as corrections to align task_spec schemas across
T1/T2/T3. No evaluation criteria were altered after pilot v0.1 completed.

---

# Amendment 6 — meta.json model correction
Date: 2026-12-15

## Issue
run_pilot.py recorded generator.model = "gemini-3.8-flash" in meta.json
(line 111) while actually calling model="gemini-3.5-flash-lite" (line 79).
Line 111 was not updated when commit 683ae4f (Amendment 2) switched the
API call to 3.5-flash-lite after a 503 UNAVAILABLE on 3.8-flash.

Result: 37 meta.json files (36 v0.2 runs + 1 v0.1 run) recorded the wrong
model identifier.

## Resolution
- run_pilot.py line 111 updated to "gemini-3.5-flash-lite".
- All 37 meta.json updated:
    generator.model = "gemini-3.5-flash-lite"
    generator.model_correction_note added (explains the audit)
- No artifacts were re-generated; evidence and verdicts are unchanged.

## Effect on results
None. The 37 artifacts were produced by 3.5-flash-lite as intended.
Only the documentation field in meta.json was wrong.
