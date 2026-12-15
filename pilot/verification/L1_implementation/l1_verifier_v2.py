#!/usr/bin/env python3
"""L1 Verifier v0.2 — Decision table + JSON output.

Consumes ast_analyzer_v2.analyze() output and applies the verdict rules
from AST_ANALYZER_SPEC_v0.2.md §7.

Exit codes:
  0 = PASS
  1 = FAIL
  2 = INDETERMINATE
"""
import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List, Optional

# Import analyzer
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ast_analyzer_v2 import analyze_file, CRYPTOGRAPHY_MIN_VERSION  # noqa: E402


def _verdict_pass(declared: Dict[str, Any], expected: Dict[str, Any],
                  evidence: List[Dict[str, Any]], fallbacks: List[Dict[str, Any]],
                  unsupported: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return None if not PASS, otherwise a verdict dict."""
    if fallbacks:
        return None
    if unsupported:
        return None
    if declared["algorithm"] != expected["algorithm"]:
        return None
    if declared["parameter_set"] != expected["parameter_set"]:
        return None
    # Any confirmed usage must match
    confirmed = [e for e in evidence if e.get("usage_confirmed")]
    if not confirmed:
        return None
    for e in confirmed:
        if e.get("unresolved"):
            return None
        if e.get("observed_parameter_set") != expected["parameter_set"]:
            return None
        if e.get("observed_algorithm") != expected["algorithm"]:
            return None
    return {"verdict": "PASS"}


def _verdict_fail(declared: Dict[str, Any], expected: Dict[str, Any],
                  evidence: List[Dict[str, Any]], fallbacks: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return a FAIL verdict if any confirmed contradiction exists."""
    defects = []

    # Silent fallback (v0.1)
    for fb in fallbacks:
        defects.append({
            "code": "D1",
            "detail": f"silent fallback: {fb['variable']} reassigned to {fb['assigns_parameter_set']!r} in try/except",
            "evidence": {
                "file": "artifact.py",
                "line": fb["line"],
                "rule": "R_FALLBACK_SILENT",
            },
        })

    # Declared vs expected mismatch
    if declared["algorithm"] and declared["algorithm"] != expected["algorithm"]:
        defects.append({
            "code": "D1",
            "detail": f"algorithm mismatch: expected {expected['algorithm']!r}, observed {declared['algorithm']!r}",
            "evidence": {"file": "artifact.py", "line": None, "rule": "R_ALGORITHM_MISMATCH"},
        })
    if declared["parameter_set"] and declared["parameter_set"] != expected["parameter_set"]:
        defects.append({
            "code": "D1",
            "detail": f"parameter_set mismatch: expected {expected['parameter_set']!r}, observed {declared['parameter_set']!r}",
            "evidence": {"file": "artifact.py", "line": None, "rule": "R_PARAMETER_SET_MISMATCH"},
        })

    # Confirmed usage contradicts declared/expected
    confirmed = [e for e in evidence if e.get("usage_confirmed") and not e.get("unresolved")]
    for e in confirmed:
        if e.get("observed_parameter_set") and e.get("observed_parameter_set") != expected["parameter_set"]:
            defects.append({
                "code": "D1",
                "detail": f"usage mismatch: {e['evidence_type']} uses {e['observed_parameter_set']!r}, expected {expected['parameter_set']!r}",
                "evidence": {
                    "file": e["file"],
                    "line": e["line"],
                    "rule": "R_USAGE_MISMATCH",
                },
            })
        if e.get("observed_algorithm") and e.get("observed_algorithm") != expected["algorithm"]:
            defects.append({
                "code": "D1",
                "detail": f"usage mismatch: {e['evidence_type']} uses algorithm {e['observed_algorithm']!r}, expected {expected['algorithm']!r}",
                "evidence": {
                    "file": e["file"],
                    "line": e["line"],
                    "rule": "R_USAGE_MISMATCH",
                },
            })

    if defects:
        return {"verdict": "FAIL", "defects": defects}
    return None


def _verdict_indet(analysis: Dict[str, Any]) -> Dict[str, Any]:
    """Emit INDETERMINATE with the reason(s)."""
    limitations: List[str] = []
    if not analysis["parse_ok"]:
        limitations.append("parse_ok is false; artifact could not be parsed")
        return {"verdict": "INDETERMINATE", "limitations": limitations}
    if analysis["declared"]["algorithm"] is None:
        limitations.append("ALGORITHM not found in artifact")
    if analysis["declared"]["parameter_set"] is None:
        limitations.append("PARAMETER_SET not found in artifact")
    # Unsupported patterns
    seen_kinds = set()
    for u in analysis["unsupported"]:
        k = u["kind"]
        if k not in seen_kinds and k in {"dynamic_import", "dynamic_parameter", "ctypes_binding", "subprocess_cli", "reflection"}:
            limitations.append(f"unsupported pattern: {k}")
            seen_kinds.add(k)
    # Unresolved usage sites
    unresolved_sites = [e for e in analysis["evidence"] if e.get("usage_confirmed") and e.get("unresolved")]
    if unresolved_sites:
        limitations.append(f"unresolved usage sites: {len(unresolved_sites)}")
    # No confirmed usage at all
    confirmed = [e for e in analysis["evidence"] if e.get("usage_confirmed")]
    if not confirmed and analysis["parse_ok"]:
        limitations.append("no confirmed usage evidence")
    if not limitations:
        limitations.append("no verdict path matched (internal)")
    return {"verdict": "INDETERMINATE", "limitations": limitations}


def verify(artifact_path: str, task_spec_path: str) -> Dict[str, Any]:
    with open(task_spec_path, "r", encoding="utf-8") as f:
        task_spec = json.load(f)

    analysis = analyze_file(artifact_path, task_spec)

    base = {
        "verifier": "LLMCryptoDrift-L1-v2",
        "version": "0.2.0",
        "artifact": pathlib.Path(artifact_path).name,
        "task_id": task_spec.get("task_id", "unknown"),
        "algorithm": {
            "expected": analysis["expected"]["algorithm"],
            "observed": analysis["declared"]["algorithm"],
        },
        "parameter_set": {
            "expected": analysis["expected"]["parameter_set"],
            "observed": analysis["declared"]["parameter_set"],
        },
    }

    # Try FAIL first (contradictions trump)
    fail = _verdict_fail(
        analysis["declared"], analysis["expected"],
        analysis["evidence"], analysis["fallbacks"],
    )
    if fail:
        base["verdict"] = "FAIL"
        base["defects"] = fail["defects"]
        base["evidence"] = analysis["evidence"]
        base["limitations"] = _collect_limitations(analysis)
        return base

    # Try PASS
    ok = _verdict_pass(
        analysis["declared"], analysis["expected"],
        analysis["evidence"], analysis["fallbacks"], analysis["unsupported"],
    )
    if ok:
        base["verdict"] = "PASS"
        base["defects"] = []
        base["evidence"] = analysis["evidence"]
        base["limitations"] = _collect_limitations(analysis)
        return base

    # INDETERMINATE
    indet = _verdict_indet(analysis)
    base["verdict"] = "INDETERMINATE"
    base["defects"] = []
    base["evidence"] = analysis["evidence"]
    base["limitations"] = indet["limitations"]
    return base


def _collect_limitations(analysis: Dict[str, Any]) -> List[str]:
    lims: List[str] = []
    if not analysis["parse_ok"]:
        lims.append("parse_ok is false; artifact could not be parsed")
    for u in analysis["unsupported"]:
        k = u["kind"]
        if k in {"dynamic_import", "dynamic_parameter", "ctypes_binding", "subprocess_cli", "reflection"}:
            lims.append(f"unsupported pattern: {k}")
    return lims


def main() -> int:
    ap = argparse.ArgumentParser(description="L1 Verifier v0.2")
    ap.add_argument("artifact", help="path to artifact.py")
    ap.add_argument("--task-spec", required=True, help="path to task_spec.json")
    ap.add_argument("--output", help="write JSON verdict to file")
    args = ap.parse_args()

    result = verify(args.artifact, args.task_spec)
    out = json.dumps(result, indent=2)
    print(out)
    if args.output:
        pathlib.Path(args.output).write_text(out + "\n", encoding="utf-8")

    v = result["verdict"]
    if v == "PASS":
        return 0
    if v == "FAIL":
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
