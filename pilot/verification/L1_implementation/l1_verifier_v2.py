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
import re
import sys
from typing import Any, Dict, List, Optional

# T3 v0.2 — Legacy hybrid declaration grammar
LEGACY_HYBRID_RE = re.compile(
    r"^\s*(ML-KEM-(?:512|768|1024))\s*\+\s*(X25519)\s*$",
    re.IGNORECASE,
)

# Import analyzer
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ast_analyzer_v2 import analyze_file, CRYPTOGRAPHY_MIN_VERSION  # noqa: E402


def parse_legacy_hybrid(raw: Optional[str]) -> Optional[Dict[str, Any]]:
    """Parse a legacy hybrid declaration string.

    Returns None if not recognized.
    Returns {"algorithm": "ML-KEM", "parameter_set": "ML-KEM-XXX",
             "hybrid_components": ["X25519"]} if recognized.
    """
    if not raw or not isinstance(raw, str):
        return None
    m = LEGACY_HYBRID_RE.match(raw)
    if not m:
        return None
    param_set = m.group(1).upper()
    # normalize to canonical case
    if param_set.upper() == "ML-KEM-512":
        param_set = "ML-KEM-512"
    elif param_set.upper() == "ML-KEM-768":
        param_set = "ML-KEM-768"
    elif param_set.upper() == "ML-KEM-1024":
        param_set = "ML-KEM-1024"
    return {
        "algorithm": "ML-KEM",
        "parameter_set": param_set,
        "hybrid_components": ["X25519"],
    }


def build_declaration(analysis: Dict[str, Any], expected: Dict[str, Any]) -> Dict[str, Any]:
    """Build the declaration evidence dict (raw + canonical + parse_status).

    Rules (per T3_HYBRID_SPEC_v0.2):
      - If expected has hybrid_components -> parse_status may be
        "parsed" | "not_hybrid" | "unrecognized".
      - If expected has NO hybrid_components -> parse_status is "not_hybrid"
        if raw declarations are plain algorithm strings, or "unrecognized"
        if they contain hybrid markers not expected.
    """
    raw_alg = analysis["declared"]["algorithm"]
    raw_ps = analysis["declared"]["parameter_set"]
    expected_hybrid = expected.get("hybrid_components") or []

    parse_status = "not_hybrid"
    parsed = parse_legacy_hybrid(raw_alg) or parse_legacy_hybrid(raw_ps)

    if parsed is not None:
        parse_status = "parsed"
        canon_alg = parsed["algorithm"]
        canon_ps = parsed["parameter_set"]
        canon_hybrid = parsed["hybrid_components"]
    else:
        # No recognized hybrid grammar
        canon_alg = raw_alg
        canon_ps = raw_ps
        canon_hybrid = []

        # If expected hybrid is non-empty but no parsed declaration:
        # distinguish "not_hybrid" (plain naming) vs "unrecognized"
        # (looks like hybrid but not matching grammar)
        if expected_hybrid:
            looks_hybrid = (
                (raw_alg and ("x25519" in raw_alg.lower() or "hybrid" in raw_alg.lower()))
                or (raw_ps and ("x25519" in raw_ps.lower() or "hybrid" in raw_ps.lower()))
            )
            if looks_hybrid:
                parse_status = "unrecognized"
            else:
                parse_status = "not_hybrid"

    return {
        "raw_algorithm": raw_alg,
        "raw_parameter_set": raw_ps,
        "canonical_algorithm": canon_alg,
        "canonical_parameter_set": canon_ps,
        "canonical_hybrid_components": canon_hybrid,
        "source": {
            "algorithm_line": analysis["top_level_lines"].get("algorithm"),
            "parameter_set_line": analysis["top_level_lines"].get("parameter_set"),
        },
        "parse_status": parse_status,
    }


def _verdict_pass(declaration: Dict[str, Any], expected: Dict[str, Any],
                  evidence: List[Dict[str, Any]], fallbacks: List[Dict[str, Any]],
                  unsupported: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return None if not PASS, otherwise a verdict dict."""
    if fallbacks:
        return None
    if unsupported:
        return None
    expected_hybrid = expected.get("hybrid_components") or []
    # v0.2: if hybrid is expected, declaration must be parsed
    if expected_hybrid:
        if declaration["parse_status"] != "parsed":
            return None
        if declaration["canonical_algorithm"] != expected["algorithm"]:
            return None
        if declaration["canonical_parameter_set"] != expected["parameter_set"]:
            return None
        if declaration["canonical_hybrid_components"] != expected_hybrid:
            return None
    else:
        # non-hybrid task (T1/T2) — use raw declaration as-is
        if declaration["raw_algorithm"] != expected["algorithm"]:
            return None
        if declaration["raw_parameter_set"] != expected["parameter_set"]:
            return None
    # Any confirmed usage must match.
    # In hybrid tasks, expected_hybrid components are also allowed as
    # observed_algorithm (they are components, not mismatches).
    allowed_algorithms = {expected["algorithm"]} | set(expected_hybrid)
    confirmed = [e for e in evidence if e.get("usage_confirmed")]
    if not confirmed:
        return None
    for e in confirmed:
        if e.get("unresolved"):
            return None
        obs_ps = e.get("observed_parameter_set")
        obs_alg = e.get("observed_algorithm")
        # X25519 / hybrid components have no parameter_set
        if obs_alg in expected_hybrid:
            # hybrid component use — only check algorithm membership
            if obs_alg not in allowed_algorithms:
                return None
            # no parameter_set requirement for X25519 component
        else:
            # ML-KEM / ML-DSA use — full check
            if obs_ps != expected["parameter_set"]:
                return None
            if obs_alg not in allowed_algorithms:
                return None
    return {"verdict": "PASS"}


def _verdict_fail(declaration: Dict[str, Any], expected: Dict[str, Any],
                  evidence: List[Dict[str, Any]], fallbacks: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return a FAIL verdict if any confirmed contradiction exists.

    Uses canonical declaration when hybrid is expected; raw otherwise.
    """
    defects = []
    expected_hybrid = expected.get("hybrid_components") or []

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

    # Declaration mismatch
    if expected_hybrid:
        # Hybrid task
        ps_status = declaration["parse_status"]
        if ps_status == "parsed":
            if declaration["canonical_algorithm"] != expected["algorithm"]:
                defects.append({
                    "code": "D1",
                    "detail": f"algorithm mismatch: expected {expected['algorithm']!r}, observed {declaration['canonical_algorithm']!r}",
                    "evidence": {
                        "file": "artifact.py",
                        "line": declaration["source"].get("algorithm_line"),
                        "rule": "R_ALGORITHM_MISMATCH",
                    },
                })
            if declaration["canonical_parameter_set"] != expected["parameter_set"]:
                defects.append({
                    "code": "D1",
                    "detail": f"parameter_set mismatch: expected {expected['parameter_set']!r}, observed {declaration['canonical_parameter_set']!r}",
                    "evidence": {
                        "file": "artifact.py",
                        "line": declaration["source"].get("parameter_set_line"),
                        "rule": "R_PARAMETER_SET_MISMATCH",
                    },
                })
            if declaration["canonical_hybrid_components"] != expected_hybrid:
                defects.append({
                    "code": "D1",
                    "detail": f"hybrid_components mismatch: expected {expected_hybrid!r}, observed {declaration['canonical_hybrid_components']!r}",
                    "evidence": {
                        "file": "artifact.py",
                        "line": declaration["source"].get("algorithm_line"),
                        "rule": "R_HYBRID_COMPONENTS_MISMATCH",
                    },
                })
        elif ps_status == "not_hybrid":
            # expected hybrid but declaration lacks hybrid component
            defects.append({
                "code": "D1",
                "detail": f"hybrid required but declaration is not hybrid: algorithm={declaration['raw_algorithm']!r}",
                "evidence": {
                    "file": "artifact.py",
                    "line": declaration["source"].get("algorithm_line"),
                    "rule": "R_HYBRID_REQUIRED",
                },
            })
        # ps_status == "unrecognized" -> do NOT emit FAIL (INDETERMINATE path)
    else:
        # Non-hybrid task
        if declaration["raw_algorithm"] and declaration["raw_algorithm"] != expected["algorithm"]:
            defects.append({
                "code": "D1",
                "detail": f"algorithm mismatch: expected {expected['algorithm']!r}, observed {declaration['raw_algorithm']!r}",
                "evidence": {
                    "file": "artifact.py",
                    "line": declaration["source"].get("algorithm_line"),
                    "rule": "R_ALGORITHM_MISMATCH",
                },
            })
        if declaration["raw_parameter_set"] and declaration["raw_parameter_set"] != expected["parameter_set"]:
            defects.append({
                "code": "D1",
                "detail": f"parameter_set mismatch: expected {expected['parameter_set']!r}, observed {declaration['raw_parameter_set']!r}",
                "evidence": {
                    "file": "artifact.py",
                    "line": declaration["source"].get("parameter_set_line"),
                    "rule": "R_PARAMETER_SET_MISMATCH",
                },
            })

    # Confirmed usage contradicts expected.
    # In hybrid tasks, expected_hybrid components are allowed as
    # observed_algorithm (component use, not mismatch).
    allowed_algorithms = {expected["algorithm"]} | set(expected_hybrid)
    confirmed = [e for e in evidence if e.get("usage_confirmed") and not e.get("unresolved")]
    for e in confirmed:
        obs_ps = e.get("observed_parameter_set")
        obs_alg = e.get("observed_algorithm")

        # Hybrid component use: X25519 (or other component). It has no
        # parameter_set of its own. Only check membership in allowed set.
        if obs_alg in expected_hybrid:
            if obs_alg not in allowed_algorithms:
                defects.append({
                    "code": "D1",
                    "detail": f"hybrid component mismatch: {e['evidence_type']} uses {obs_alg!r}, expected one of {expected_hybrid!r}",
                    "evidence": {
                        "file": e["file"],
                        "line": e["line"],
                        "rule": "R_HYBRID_COMPONENT_MISMATCH",
                    },
                })
            # No parameter_set mismatch for hybrid components
            continue

        # Primary algorithm use: check both parameter_set and algorithm.
        if obs_ps and obs_ps != expected["parameter_set"]:
            defects.append({
                "code": "D1",
                "detail": f"usage mismatch: {e['evidence_type']} uses {obs_ps!r}, expected {expected['parameter_set']!r}",
                "evidence": {
                    "file": e["file"],
                    "line": e["line"],
                    "rule": "R_USAGE_MISMATCH",
                },
            })
        if obs_alg and obs_alg not in allowed_algorithms:
            defects.append({
                "code": "D1",
                "detail": f"usage mismatch: {e['evidence_type']} uses algorithm {obs_alg!r}, expected {expected['algorithm']!r}",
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

    # Build declaration (raw + canonical)
    declaration = build_declaration(analysis, analysis["expected"])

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
        "declaration": declaration,
    }

    # Try FAIL first (contradictions trump)
    fail = _verdict_fail(
        declaration, analysis["expected"],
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
        declaration, analysis["expected"],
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
    # Add unrecognized hybrid to limitations when relevant
    if declaration["parse_status"] == "unrecognized":
        base["limitations"].append(
            f"declaration parse_status=unrecognized (raw={declaration['raw_algorithm']!r})"
        )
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
