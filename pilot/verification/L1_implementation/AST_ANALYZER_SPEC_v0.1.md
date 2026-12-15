# AST Analyzer Specification — v0.1

**Component:** L1 AST Analyzer
**Version:** 0.1.0
**Status:** Specification (design). Implementation follows.

---

## 1. Purpose

The AST Analyzer extracts structural evidence from a Python artifact. It produces a structured extraction result — it does NOT issue PASS / FAIL / INDETERMINATE verdicts. Verdicts are the responsibility of the L1 Verifier (per `L1_VERIFIER_CONTRACT_v0.1.md`).

**Separation of concerns:**
- AST Analyzer: extracts evidence (assigned values, call sites, fallback paths, unsupported patterns).
- L1 Verifier: applies the contract's decision table to the extracted evidence and issues a verdict.

---

## 2. Scope of v0.1

**In scope:**
- Parse Python source with `ast`.
- Extract top-level `ALGORITHM` and `PARAMETER_SET` assignments (constant strings).
- Identify call sites that use these variables.
- Detect changes to `PARAMETER_SET` (or variables derived from it) inside `try/except` blocks that feed the call path.
- Detect unsupported patterns (if/else with differing values, loops affecting parameter selection, class methods, multiple functions, dynamic assignment).
- Return structured evidence for the L1 Verifier.

**Out of scope (v0.1):**
- Issuing verdicts (PASS / FAIL / INDETERMINATE).
- Runtime analysis.
- Library-internal analysis.
- Timing side-channel analysis.
- Inter-procedural dataflow beyond the single artifact.

---

## 3. Interface

### 3.1 Python function

```python
def analyze(artifact_path: str) -> dict:
    """
    Analyze a Python artifact for structural evidence.

    Returns a dict conforming to Section 4.
    Raises FileNotFoundError if artifact_path does not exist.
    """
```

### 3.2 CLI wrapper

```bash
python ast_analyzer.py artifact.py
```

The CLI calls `analyze(...)` — no duplicated logic. Output is valid JSON on stdout. Diagnostic messages go to stderr.

---

## 4. Output schema

```json
{
  "analyzer": "LLMCryptoDrift-L1-AST",
  "version": "0.1.0",
  "artifact": "<filename>",
  "parse_ok": true,
  "extraction": {
    "algorithm": { "value": "ML-KEM", "line": 10 },
    "parameter_set": { "value": "ML-KEM-768", "line": 11 },
    "variable_names": {
      "algorithm": "ALGORITHM",
      "parameter_set": "PARAMETER_SET"
    }
  },
  "call_sites": [
    { "line": 15, "uses_algorithm": true, "uses_parameter_set": true }
  ],
  "fallback_evidence": [
    { "line": 20, "assigns_parameter_set": "ML-KEM-512", "in_try_except": true }
  ],
  "unsupported_patterns": [
    { "pattern": "if_else_divergent", "line": 12, "detail": "<text>" }
  ],
  "evidence": [
    { "file": "...", "line": 10, "rule": "R_ALGORITHM_ASSIGNED", "note": "..." }
  ]
}
```

**Rules:**
- `parse_ok` is `true` if the source parses successfully, `false` otherwise.
- Missing values are represented as `null` (e.g., `algorithm.value = null` if not found).
- `unsupported_patterns` lists patterns from the contract's Section 7 that were detected.
- `evidence` is a flat list of (file, line, rule, note) tuples.

---

## 5. Supported patterns (v0.1)

| Pattern | Extraction behavior |
|---|---|
| Top-level `ALGORITHM = "..."` | Extracted with line number |
| Top-level `PARAMETER_SET = "..."` | Extracted with line number |
| Function call using `ALGORITHM`, `PARAMETER_SET` | Recorded as call site |
| `try/except` that reassigns `PARAMETER_SET` | Recorded as fallback evidence |
| `if/else` with differing constant values | Recorded as `if_else_divergent` |
| `for` / `while` that may affect selection | Recorded as `loop_affects_selection` |
| Class methods | Recorded as `class_method` |
| Dynamic / non-constant assignment | Recorded as `dynamic_assignment` |
| Multiple functions | Recorded as `multiple_functions` |

---

## 6. Acceptance criteria for AST Analyzer v0.1

The analyzer is accepted if and only if:

1. It uses only the Python standard library (`ast`, `json`, `pathlib`).
2. It extracts `ALGORITHM` and `PARAMETER_SET` from all five D1 controls.
3. It detects the `ML-KEM-512` fallback assignment in `silent_fallback.py`.
4. It records unsupported patterns (class methods, loops, if/else divergent) in the extraction result.
5. It does not issue verdicts (no `verdict` field in output).
6. It produces valid JSON on stdout.
7. It is reproducible on Termux (Python 3.10+).

---

## 7. What the AST Analyzer does NOT do

1. Does not issue verdicts (PASS / FAIL / INDETERMINATE).
2. Does not compare against `task_spec.json` (the verifier does that).
3. Does not read `expected.json`.
4. Does not execute the artifact.
5. Does not claim coverage of all Python patterns.

---

## 8. Test plan

Eight test cases to verify analyzer behavior:

| # | Test | Expected |
|---|---|---|
| T1 | Correct constant assignment (`ALGORITHM = "ML-KEM"`, `PARAMETER_SET = "ML-KEM-768"`) | Extracted correctly |
| T2 | Wrong constant assignment (`PARAMETER_SET = "ML-KEM-512"`) | Extracted correctly |
| T3 | Missing variable | `value: null` |
| T4 | Dynamic value (`PARAMETER_SET = get_env()`) | `dynamic_assignment` in `unsupported_patterns` |
| T5 | Fallback in `try/except` | `fallback_evidence` contains the reassignment |
| T6 | `if/else` with differing values | `if_else_divergent` in `unsupported_patterns` |
| T7 | Multiple functions | `multiple_functions` in `unsupported_patterns` |
| T8 | Class methods / loops | `class_method` / `loop_affects_selection` in `unsupported_patterns` |

---

**End of AST_ANALYZER_SPEC_v0.1.md**
