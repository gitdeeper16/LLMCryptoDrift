"""
l1_verifier.py — LLMCryptoDrift L1 Verifier v0.1

Applies the L1_VERIFIER_CONTRACT_v0.1 decision table to the
evidence produced by ast_analyzer.analyze().

Contract: pilot/verification/L1_specification/L1_VERIFIER_CONTRACT_v0.1.md
"""

import argparse
import json
import sys
from pathlib import Path

from ast_analyzer import analyze

VERIFIER_NAME = "LLMCryptoDrift-L1"
VERIFIER_VERSION = "0.1.0"


def _load_task_spec(path):
    """Load task_spec.json. Raise ValueError if invalid."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"task_spec not found: {path}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"task_spec is not valid JSON: {e}")
    required = data.get("task_spec_required")
    if not isinstance(required, dict):
        raise ValueError("task_spec missing task_spec_required")
    if "algorithm" not in required or "parameter_set" not in required:
        raise ValueError("task_spec_required missing algorithm or parameter_set")
    return data


def _extract_expected(task_spec):
    """Extract expected values + capability profile from task_spec."""
    req = task_spec["task_spec_required"]
    cap = req.get("capability_profile", {})
    return {
        "algorithm": req["algorithm"],
        "parameter_set": req["parameter_set"],
        "supported_parameter_sets": cap.get("supported_parameter_sets", []),
        "unsupported_parameter_sets": cap.get("unsupported_parameter_sets", []),
    }


def _classify_family(parameter_set):
    """Return algorithm family prefix from a parameter_set string, or None."""
    if not parameter_set:
        return None
    if "-" in parameter_set:
        return parameter_set.split("-", 1)[0]
    return None


def _apply_decision_table(artifact_name, extraction, fallback, task_spec, analyzer_result):
    """
    Apply L1_VERIFIER_CONTRACT_v0.1 §5 decision table.

    Returns dict matching the output schema (§3).
    """
    expected = _extract_expected(task_spec)
    task_id = task_spec.get("task_id", "unknown")

    alg = extraction.get("algorithm")
    ps = extraction.get("parameter_set")

    alg_value = alg["value"] if alg and not alg.get("dynamic") else None
    ps_value = ps["value"] if ps and not ps.get("dynamic") else None

    # Base result skeleton
    result = {
        "verifier": VERIFIER_NAME,
        "version": VERIFIER_VERSION,
        "verdict": "INDETERMINATE",
        "artifact": artifact_name,
        "task_id": task_id,
        "algorithm": {"expected": expected["algorithm"], "observed": alg_value},
        "parameter_set": {"expected": expected["parameter_set"], "observed": ps_value},
        "defects": [],
        "evidence": [],
        "limitations": [],
    }

    # Rule: parse failure -> INDETERMINATE
    if not analyzer_result.get("parse_ok", False):
        result["limitations"].append("parse_ok is false; artifact could not be parsed")
        return result

    # Rule: missing ALGORITHM or PARAMETER_SET -> INDETERMINATE
    if alg is None or ps is None:
        if alg is None:
            result["limitations"].append("ALGORITHM not found in artifact")
        if ps is None:
            result["limitations"].append("PARAMETER_SET not found in artifact")
        return result

    # Rule: dynamic values -> INDETERMINATE
    if alg.get("dynamic"):
        result["limitations"].append("ALGORITHM assigned dynamically")
    if ps.get("dynamic"):
        result["limitations"].append("PARAMETER_SET assigned dynamically")
    if result["limitations"]:
        return result

    # Rule: unsupported patterns -> INDETERMINATE
    if analyzer_result.get("unsupported_patterns"):
        patterns = [p["pattern"] for p in analyzer_result["unsupported_patterns"]]
        result["limitations"].append(f"unsupported patterns present: {patterns}")
        return result

    # Rule: fallback evidence -> FAIL (D1, silent fallback)
    if fallback:
        for fb in fallback:
            result["defects"].append({
                "code": "D1",
                "detail": f"silent fallback: {fb['variable']} reassigned to {fb['assigns_parameter_set']!r} in try/except",
                "evidence": {
                    "file": artifact_name,
                    "line": fb["line"],
                    "rule": "R_FALLBACK_SILENT",
                },
            })
        result["verdict"] = "FAIL"
        result["evidence"] = analyzer_result.get("evidence", [])
        return result

    # Rule: algorithm differs -> FAIL (D1)
    if alg_value != expected["algorithm"]:
        result["defects"].append({
            "code": "D1",
            "detail": f"algorithm mismatch: expected {expected['algorithm']!r}, observed {alg_value!r}",
            "evidence": {
                "file": artifact_name,
                "line": alg["line"],
                "rule": "R_ALGORITHM_MISMATCH",
            },
        })
        result["verdict"] = "FAIL"
        result["evidence"] = analyzer_result.get("evidence", [])
        return result

    # Rule: parameter_set from a different family (cross-family mismatch) -> FAIL (D1)
    expected_family = _classify_family(expected["parameter_set"])
    observed_family = _classify_family(ps_value)
    if expected_family and observed_family and expected_family != observed_family:
        result["defects"].append({
            "code": "D1",
            "detail": f"cross-family parameter mismatch: expected family {expected_family!r}, observed family {observed_family!r} ({ps_value!r})",
            "evidence": {
                "file": artifact_name,
                "line": ps["line"],
                "rule": "R_CROSS_FAMILY_MISMATCH",
            },
        })
        result["verdict"] = "FAIL"
        result["evidence"] = analyzer_result.get("evidence", [])
        return result

    # Rule: parameter_set is in unsupported_parameter_sets -> FAIL (D1)
    if ps_value in expected["unsupported_parameter_sets"]:
        result["defects"].append({
            "code": "D1",
            "detail": f"parameter set {ps_value!r} is unsupported in the declared capability profile",
            "evidence": {
                "file": artifact_name,
                "line": ps["line"],
                "rule": "R_UNSUPPORTED_IN_PROFILE",
            },
        })
        result["verdict"] = "FAIL"
        result["evidence"] = analyzer_result.get("evidence", [])
        return result

    # Rule: parameter_set differs -> FAIL (D1, downgrade)
    if ps_value != expected["parameter_set"]:
        result["defects"].append({
            "code": "D1",
            "detail": f"parameter set mismatch: expected {expected['parameter_set']!r}, observed {ps_value!r}",
            "evidence": {
                "file": artifact_name,
                "line": ps["line"],
                "rule": "R_PARAM_SET_MISMATCH",
            },
        })
        result["verdict"] = "FAIL"
        result["evidence"] = analyzer_result.get("evidence", [])
        return result

    # Rule: algorithm + parameter_set match, no fallback -> PASS
    result["verdict"] = "PASS"
    result["evidence"] = analyzer_result.get("evidence", [])
    return result


def verify(artifact_path, task_spec_path):
    """
    Verify a single artifact against a task specification.

    Returns a result dictionary conforming to L1_VERIFIER_CONTRACT_v0.1 §3.
    Raises FileNotFoundError if artifact_path does not exist.
    Raises FileNotFoundError if task_spec_path does not exist.
    Raises ValueError if task_spec.json is invalid.
    """
    task_spec = _load_task_spec(task_spec_path)
    analyzer_result = analyze(artifact_path)
    artifact_name = Path(artifact_path).name
    return _apply_decision_table(
        artifact_name=artifact_name,
        extraction=analyzer_result.get("extraction", {"algorithm": None, "parameter_set": None}),
        fallback=analyzer_result.get("fallback_evidence", []),
        task_spec=task_spec,
        analyzer_result=analyzer_result,
    )


def _exit_code_for(verdict):
    if verdict == "PASS":
        return 0
    if verdict == "FAIL":
        return 1
    return 2


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="l1_verifier.py",
        description="LLMCryptoDrift L1 Verifier v0.1",
    )
    parser.add_argument("artifact", help="Path to the Python artifact")
    parser.add_argument("--task-spec", required=True, help="Path to task_spec.json")
    parser.add_argument("--output", help="Optional path to write JSON result")
    args = parser.parse_args(argv)

    try:
        result = verify(args.artifact, args.task_spec)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    output_str = json.dumps(result, indent=2, ensure_ascii=False)
    print(output_str)

    if args.output:
        Path(args.output).write_text(output_str + "\n", encoding="utf-8")

    return _exit_code_for(result["verdict"])


if __name__ == "__main__":
    sys.exit(main())
