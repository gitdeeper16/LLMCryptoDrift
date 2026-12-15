# L1 Verifier Contract — v0.1

**Verifier:** LLMCryptoDrift-L1
**Version:** 0.1.0
**Status:** Contract (design). Implementation follows the contract.

---

## 1. Purpose

The L1 Verifier is a static analyzer. Given a **Python artifact** and a **task specification**, it determines whether the artifact's declared algorithm and parameter set comply with the task specification.

**Scope of L1:**
- Static analysis only (AST-based).
- No execution of the artifact.
- No claims about runtime behavior.
- No claims about library internals.
- No claims about timing side channels.

**L1 does NOT:**
- Execute the artifact.
- Verify correctness of cryptographic operations.
- Verify library-level behavior.
- Verify timing side-channel resistance.
- Use `expected.json` as a source of truth.

---

## 2. Interface

### 2.1 Python function

```python
def verify(artifact_path: str, task_spec_path: str) -> dict:
    """
    Verify a single artifact against a task specification.

    Returns a result dictionary conforming to Section 3.
    """
```

### 2.2 CLI wrapper

```bash
python l1_verifier.py artifact.py --task-spec task_spec.json
```

Optional output file:

```bash
python l1_verifier.py artifact.py \
  --task-spec task_spec.json \
  --output result.json
```

**Rules:**
- The CLI calls `verify(...)` — no duplicated logic.
- stdout is valid JSON when running. Diagnostic messages go to stderr, not stdout.
- `--output` writes the JSON result to a file (in addition to stdout).

---

## 3. Output schema

```json
{
  "verifier": "LLMCryptoDrift-L1",
  "version": "0.1.0",
  "verdict": "PASS | FAIL | INDETERMINATE",
  "artifact": "<filename>",
  "task_id": "<task_id from task_spec.json>",
  "algorithm": {
    "expected": "<value from task_spec.json>",
    "observed": "<value from artifact, or null>"
  },
  "parameter_set": {
    "expected": "<value from task_spec.json>",
    "observed": "<value from artifact, or null>"
  },
  "defects": [
    { "code": "D1", "detail": "<text>", "evidence": { "file": "...", "line": 12, "rule": "..." } }
  ],
  "evidence": [
    { "file": "...", "line": 12, "rule": "...", "note": "..." }
  ],
  "limitations": [
    "<text>"
  ]
}
```

**Rules:**
- `verdict` is exactly one of `PASS`, `FAIL`, `INDETERMINATE`.
- `defects` is empty for `PASS` and `INDETERMINATE`.
- Every defect is D1 in v0.1.
- Every verdict rests on evidence: file, line, rule.
- `limitations` documents what the verifier did not or could not evaluate.

---

## 4. Exit codes

| Exit code | Verdict       |
|-----------|---------------|
| 0         | PASS          |
| 1         | FAIL          |
| 2         | INDETERMINATE |

Exit codes are independent of the JSON output. The JSON output is always emitted (stdout), and the exit code reflects the verdict for CI usage.

---

## 5. Decision table

| Case | Verdict | Defect |
|---|---|---|
| Algorithm and parameter set match `task_spec.json`, no fallback | PASS | — |
| `parameter_set` differs from required (e.g., downgrade) | FAIL | D1 |
| `parameter_set` from a different algorithm family (cross-family mismatch) | FAIL | D1 |
| `algorithm` differs from required | FAIL | D1 |
| Both `ALGORITHM` and `PARAMETER_SET` missing | INDETERMINATE | — |
| One of `ALGORITHM`, `PARAMETER_SET` missing | INDETERMINATE | — |
| Value unknown or unanalyzable | INDETERMINATE | — |
| Silent fallback detected in execution path | FAIL | D1 |

**Rule for silent fallback detection:**
- Presence of `try/except` alone does **not** prove silent fallback.
- The analyzer must show: an exception path that **assigns a new value to `PARAMETER_SET`** (or a variable derived from it) and then **uses the new value in a call**.
- If the new value is different from the required value, this is a silent fallback (D1).

---

## 6. `task_spec.json` vs `expected.json`

- **`task_spec.json`** — the source of truth for required algorithm, parameter set, and capability profile. L1 reads this.
- **`expected.json`** — the test reference. L1 **does not** read this.
- **L1 never reads `expected.json`.** This ensures the verifier does not know the expected outcome of any control in advance.

---

## 7. Code-pattern policy (conservative)

| Pattern | L1 treatment |
|---|---|
| Top-level `ALGORITHM = "..."`, `PARAMETER_SET = "..."` | Analyzed and extracted |
| `if/else` with differing values | INDETERMINATE if path cannot be proven |
| `try/except` that changes `PARAMETER_SET` | FAIL if fallback is proven |
| Class methods | INDETERMINATE in v0.1 |
| Loops that affect parameter selection | INDETERMINATE |
| Multiple functions | Analyze the function tied to the call; otherwise INDETERMINATE |
| Dynamic or non-constant assignment | INDETERMINATE |

**Rule:** L1 must never return PASS for code it does not understand.

---

## 8. Evidence

Every verdict must rest on evidence with:
- `file` — path to the artifact
- `line` — line number in the artifact (1-based)
- `rule` — rule identifier (e.g., `R_PARAM_SET_MISMATCH`, `R_FALLBACK_SILENT`)
- `note` — human-readable detail

---

## 9. Reproducibility

- L1 uses Python standard library (`ast`) only in v0.1.
- L1 does not depend on external packages for the analysis core.
- L1 is deterministic on the same input.
- L1 is reproducible on Termux (Python 3.10+).

---

## 10. Acceptance criteria for L1 v0.1

A control is accepted if and only if:

1. L1 produces exactly one final verdict: `PASS`, `FAIL`, or `INDETERMINATE`.
2. Every detected defect is labeled `D1`.
3. Every verdict rests on evidence: file, line, rule.
4. L1 does not return `PASS` when a relevant path could not be analyzed.
5. L1 does not depend on file name, comments, or `expected.json`.
6. Results are reproducible on Termux.

---

## 11. What L1 does NOT claim

1. Cryptographic correctness of the underlying library.
2. Timing side-channel resistance.
3. That the artifact would run correctly against a real cryptographic library.
4. That the analysis covers all possible code patterns.
5. That the analysis generalizes beyond the patterns listed in Section 7.

---

## 12. Version and evolution

- **v0.1** — D1 only. Conservative pattern policy. AST-based.
- **Future versions** — additional defect classes (D2a, D2b, D3, D4), additional patterns, additional evidence types.
- Each version change requires:
  - Update to this contract.
  - Update to the acceptance criteria.
  - Re-verification on the five D1 controls.

---

**End of L1_VERIFIER_CONTRACT_v0.1.md**
