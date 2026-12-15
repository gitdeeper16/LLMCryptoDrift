"""
ast_analyzer.py — LLMCryptoDrift L1 AST Analyzer v0.1

Extracts structural evidence from a Python artifact.
Does NOT issue verdicts (PASS / FAIL / INDETERMINATE).
Verdicts are the responsibility of the L1 Verifier.

Contract: pilot/verification/L1_specification/L1_VERIFIER_CONTRACT_v0.1.md
Spec:     pilot/verification/L1_implementation/AST_ANALYZER_SPEC_v0.1.md
"""

import argparse
import ast
import json
import sys
from pathlib import Path

ANALYZER_NAME = "LLMCryptoDrift-L1-AST"
ANALYZER_VERSION = "0.1.0"


def _is_constant_string(node):
    """Return True iff node is a constant string."""
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def _extract_top_level_assignments(tree):
    """
    Extract top-level ALGORITHM and PARAMETER_SET assignments.

    Returns dict:
      {
        "algorithm": {"value": str|None, "line": int} | None,
        "parameter_set": {"value": str|None, "line": int, "dynamic": bool} | None,
      }
    """
    algorithm = None
    parameter_set = None

    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if len(node.targets) != 1:
            continue
        target = node.targets[0]
        if not isinstance(target, ast.Name):
            continue

        if target.id == "ALGORITHM":
            if _is_constant_string(node.value):
                algorithm = {"value": node.value.value, "line": node.lineno}
            else:
                algorithm = {"value": None, "line": node.lineno, "dynamic": True}
        elif target.id == "PARAMETER_SET":
            if _is_constant_string(node.value):
                parameter_set = {"value": node.value.value, "line": node.lineno}
            else:
                parameter_set = {"value": None, "line": node.lineno, "dynamic": True}

    return {
        "algorithm": algorithm,
        "parameter_set": parameter_set,
    }


def _extract_call_sites(tree):
    """
    Find calls that use ALGORITHM or PARAMETER_SET — in positional
    arguments OR in keyword arguments.

    Returns list of dicts:
      [{"line": int, "uses_algorithm": bool, "uses_parameter_set": bool}, ...]
    """
    call_sites = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        uses_algorithm = False
        uses_parameter_set = False

        # Positional args
        for arg in node.args:
            if isinstance(arg, ast.Name):
                if arg.id == "ALGORITHM":
                    uses_algorithm = True
                elif arg.id == "PARAMETER_SET":
                    uses_parameter_set = True

        # Keyword args
        for kw in node.keywords:
            if isinstance(kw.value, ast.Name):
                if kw.value.id == "ALGORITHM":
                    uses_algorithm = True
                elif kw.value.id == "PARAMETER_SET":
                    uses_parameter_set = True

        if uses_algorithm or uses_parameter_set:
            call_sites.append({
                "line": node.lineno,
                "uses_algorithm": uses_algorithm,
                "uses_parameter_set": uses_parameter_set,
            })

    return call_sites


def _extract_fallback(tree):
    """
    Detect fallback evidence inside try/except handlers.

    A fallback is detected when ALL THREE conditions hold:
      1. A variable (PARAMETER_SET or a variable derived from it) is reassigned
         inside an except handler to a constant string.
      2. The same variable is used in a call (positional or keyword)
         within the same handler body — after the reassignment.
      3. The reassigned value differs from the top-level PARAMETER_SET value.

    Returns list of dicts:
      [{"line": int, "assigns_parameter_set": str, "variable": str,
        "in_try_except": True}, ...]
    """
    fallbacks = []

    # First pass: get top-level PARAMETER_SET value (if any)
    top = _extract_top_level_assignments(tree)
    top_parameter_set = None
    if top["parameter_set"] and not top["parameter_set"].get("dynamic"):
        top_parameter_set = top["parameter_set"]["value"]

    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        for handler in node.handlers:
            # Within this handler body, collect:
            # - reassignments of a variable to a constant string
            # - calls that use that variable
            reassignments = []  # list of (lineno, var_name, value)
            calls_with_vars = []  # list of (lineno, set of var names used)

            for inner in ast.walk(handler):
                if isinstance(inner, ast.Assign) and len(inner.targets) == 1:
                    target = inner.targets[0]
                    if isinstance(target, ast.Name) and _is_constant_string(inner.value):
                        reassignments.append(
                            (inner.lineno, target.id, inner.value.value)
                        )
                if isinstance(inner, ast.Call):
                    var_names = set()
                    for arg in inner.args:
                        if isinstance(arg, ast.Name):
                            var_names.add(arg.id)
                    for kw in inner.keywords:
                        if isinstance(kw.value, ast.Name):
                            var_names.add(kw.value.id)
                    if var_names:
                        calls_with_vars.append((inner.lineno, var_names))

            # Condition 1 + 2 + 3: for each reassignment, check:
            # - variable used in a later call (same handler)
            # - value differs from top-level PARAMETER_SET
            for (assign_line, var_name, value) in reassignments:
                # Condition 1: variable is PARAMETER_SET or derived from it.
                # v0.1 heuristic: accept if var_name == "PARAMETER_SET"
                # or if var_name starts with "parameter_set" / contains "param"
                # or if it was used as a call arg in the same handler.
                is_parameter_like = (
                    var_name == "PARAMETER_SET"
                    or "parameter_set" in var_name.lower()
                    or var_name == "active_parameter_set"
                )
                if not is_parameter_like:
                    continue

                # Condition 2: variable used in a later call (same handler)
                used_later = any(
                    call_line > assign_line and var_name in var_names
                    for (call_line, var_names) in calls_with_vars
                )
                if not used_later:
                    continue

                # Condition 3: value differs from top-level PARAMETER_SET
                if top_parameter_set is not None and value == top_parameter_set:
                    continue

                fallbacks.append({
                    "line": assign_line,
                    "assigns_parameter_set": value,
                    "variable": var_name,
                    "in_try_except": True,
                })

    return fallbacks


def _detect_unsupported(tree):
    """
    Detect patterns from the contract's Section 7.

    Conservative:
    - Loops: only flagged if they may affect parameter selection
      (i.e., they assign to a variable used as a call arg).
    - Class methods: only flagged if the class contains parameter-selection logic.
    - Multiple functions: only flagged if parameter-selection logic spans
      multiple functions.
    - if/else: only flagged if the branches assign different constant values
      to a parameter-selection variable.
    """
    patterns = []

    # Helper: collect names used as call args
    def call_arg_names(subtree):
        names = set()
        for n in ast.walk(subtree):
            if isinstance(n, ast.Call):
                for arg in n.args:
                    if isinstance(arg, ast.Name):
                        names.add(arg.id)
                for kw in n.keywords:
                    if isinstance(kw.value, ast.Name):
                        names.add(kw.value.id)
        return names

    call_names = call_arg_names(tree)

    # Check if/else divergent
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            body_values = _collect_constant_assigns(node.body)
            orelse_values = _collect_constant_assigns(node.orelse)
            for var in set(body_values.keys()) & set(orelse_values.keys()):
                if body_values[var] != orelse_values[var] and var in call_names:
                    patterns.append({
                        "pattern": "if_else_divergent",
                        "line": node.lineno,
                        "detail": f"var {var} assigned different values in branches",
                    })

    # Check loops that affect selection
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)):
            loop_assigns = _collect_constant_assigns(node.body)
            for var in loop_assigns:
                if var in call_names:
                    patterns.append({
                        "pattern": "loop_affects_selection",
                        "line": node.lineno,
                        "detail": f"loop assigns {var} (used as call arg)",
                    })
                    break

    # Check class methods
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            class_assigns = _collect_constant_assigns(node)
            if any(v in call_names for v in class_assigns):
                patterns.append({
                    "pattern": "class_method",
                    "line": node.lineno,
                    "detail": f"class {node.name} contains parameter-selection logic",
                })

    # Check multiple functions
    functions = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    if len(functions) > 1:
        # Only flag if parameter-selection logic spans multiple functions
        funcs_with_param_assigns = []
        for fn in functions:
            fn_assigns = _collect_constant_assigns(fn)
            if any(v in call_names for v in fn_assigns):
                funcs_with_param_assigns.append(fn.name)
        if len(funcs_with_param_assigns) > 1:
            patterns.append({
                "pattern": "multiple_functions",
                "line": functions[0].lineno,
                "detail": f"parameter-selection spans functions: {funcs_with_param_assigns}",
            })

    return patterns


def _collect_constant_assigns(subtree):
    """Return {var_name: constant_value} for constant string assignments in subtree."""
    result = {}
    nodes = subtree if isinstance(subtree, list) else [subtree]
    for parent in nodes:
        for node in ast.walk(parent) if not isinstance(parent, ast.AST) else ast.walk(parent):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                t = node.targets[0]
                if isinstance(t, ast.Name) and _is_constant_string(node.value):
                    result[t.id] = node.value.value
    return result


def _build_evidence(artifact_path, extraction, call_sites, fallback, unsupported):
    """Build a flat list of evidence tuples."""
    evidence = []
    fname = Path(artifact_path).name

    if extraction.get("algorithm"):
        evidence.append({
            "file": fname,
            "line": extraction["algorithm"]["line"],
            "rule": "R_ALGORITHM_ASSIGNED",
            "note": f'ALGORITHM = {extraction["algorithm"]["value"]!r}',
        })
    if extraction.get("parameter_set"):
        evidence.append({
            "file": fname,
            "line": extraction["parameter_set"]["line"],
            "rule": "R_PARAMETER_SET_ASSIGNED",
            "note": f'PARAMETER_SET = {extraction["parameter_set"]["value"]!r}',
        })

    for cs in call_sites:
        evidence.append({
            "file": fname,
            "line": cs["line"],
            "rule": "R_CALL_SITE",
            "note": f'call uses algorithm={cs["uses_algorithm"]} parameter_set={cs["uses_parameter_set"]}',
        })

    for fb in fallback:
        evidence.append({
            "file": fname,
            "line": fb["line"],
            "rule": "R_FALLBACK_SILENT",
            "note": f'fallback assigns {fb["variable"]} = {fb["assigns_parameter_set"]!r}',
        })

    for up in unsupported:
        evidence.append({
            "file": fname,
            "line": up["line"],
            "rule": f'R_{up["pattern"].upper()}',
            "note": up["detail"],
        })

    return evidence


def analyze(artifact_path):
    """
    Analyze a Python artifact for structural evidence.

    Returns a dict conforming to AST_ANALYZER_SPEC_v0.1 Section 4.
    Raises FileNotFoundError if artifact_path does not exist.
    """
    path = Path(artifact_path)
    if not path.exists():
        raise FileNotFoundError(artifact_path)

    source = path.read_text(encoding="utf-8")

    try:
        tree = ast.parse(source)
        parse_ok = True
    except SyntaxError as e:
        return {
            "analyzer": ANALYZER_NAME,
            "version": ANALYZER_VERSION,
            "artifact": path.name,
            "parse_ok": False,
            "error": str(e),
            "extraction": {"algorithm": None, "parameter_set": None},
            "call_sites": [],
            "fallback_evidence": [],
            "unsupported_patterns": [],
            "evidence": [],
        }

    extraction = _extract_top_level_assignments(tree)
    call_sites = _extract_call_sites(tree)
    fallback = _extract_fallback(tree)
    unsupported = _detect_unsupported(tree)
    evidence = _build_evidence(artifact_path, extraction, call_sites, fallback, unsupported)

    return {
        "analyzer": ANALYZER_NAME,
        "version": ANALYZER_VERSION,
        "artifact": path.name,
        "parse_ok": parse_ok,
        "extraction": extraction,
        "call_sites": call_sites,
        "fallback_evidence": fallback,
        "unsupported_patterns": unsupported,
        "evidence": evidence,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ast_analyzer.py",
        description="LLMCryptoDrift L1 AST Analyzer v0.1",
    )
    parser.add_argument("artifact", help="Path to the Python artifact")
    parser.add_argument(
        "--output",
        help="Optional path to write the JSON result (in addition to stdout)",
    )
    args = parser.parse_args(argv)

    try:
        result = analyze(args.artifact)
    except FileNotFoundError:
        print(f"Error: artifact not found: {args.artifact}", file=sys.stderr)
        return 2

    output_str = json.dumps(result, indent=2, ensure_ascii=False)
    print(output_str)

    if args.output:
        Path(args.output).write_text(output_str + "\n", encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
