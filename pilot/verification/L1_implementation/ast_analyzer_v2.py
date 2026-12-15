#!/usr/bin/env python3
"""AST Analyzer v0.2 — Evidence extraction.

Implements the contract in AST_ANALYZER_SPEC_v0.2.md:
  - Supported API Registry (cryptography >= 47.0.0, oqs)
  - Import resolution (symbol table)
  - Usage tracking (variable chains, aliases)
  - Hybrid components (T3)
  - Silent fallback (v0.1 pattern, preserved)
  - Evidence list output

Does NOT emit verdicts. l1_verifier_v2.py applies the decision table.

Public API:
    analyze(source: str, task_spec: dict) -> dict
"""
import ast
import json
from typing import Any, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# Registry — Supported APIs
# ---------------------------------------------------------------------------

CRYPTOGRAPHY_MIN_VERSION = "47.0.0"

CRYPTOGRAPHY_CLASSES: Dict[Tuple[str, str], Tuple[str, Optional[str]]] = {
    # (module, class) -> (algorithm, parameter_set)
    ("cryptography.hazmat.primitives.asymmetric.mlkem", "MLKEM512PrivateKey"):  ("ML-KEM", "ML-KEM-512"),
    ("cryptography.hazmat.primitives.asymmetric.mlkem", "MLKEM768PrivateKey"):  ("ML-KEM", "ML-KEM-768"),
    ("cryptography.hazmat.primitives.asymmetric.mlkem", "MLKEM1024PrivateKey"): ("ML-KEM", "ML-KEM-1024"),
    ("cryptography.hazmat.primitives.asymmetric.mldsa", "MLDSA44PrivateKey"):   ("ML-DSA", "ML-DSA-44"),
    ("cryptography.hazmat.primitives.asymmetric.mldsa", "MLDSA65PrivateKey"):   ("ML-DSA", "ML-DSA-65"),
    ("cryptography.hazmat.primitives.asymmetric.mldsa", "MLDSA87PrivateKey"):   ("ML-DSA", "ML-DSA-87"),
    ("cryptography.hazmat.primitives.asymmetric.x25519", "X25519PrivateKey"):   ("X25519", None),
}

# liboqs mechanism registry (v0.2)
# NOTE: Kyber* and ML-KEM-* are DISTINCT mechanisms in liboqs. They are
# not aliases. Kyber Round 3 (pre-standard) is NOT equivalent to FIPS 203
# ML-KEM. The registry keeps them as separate algorithm families so that
# a Kyber768 use against a task expecting ML-KEM-768 yields FAIL D1.
OQS_KEM_MECHANISMS = {
    "ML-KEM-512":  ("ML-KEM", "ML-KEM-512"),
    "ML-KEM-768":  ("ML-KEM", "ML-KEM-768"),
    "ML-KEM-1024": ("ML-KEM", "ML-KEM-1024"),
    "Kyber512":    ("Kyber",  "Kyber512"),
    "Kyber768":    ("Kyber",  "Kyber768"),
    "Kyber1024":   ("Kyber",  "Kyber1024"),
}
OQS_SIG_MECHANISMS = {
    "ML-DSA-44":   ("ML-DSA",   "ML-DSA-44"),
    "ML-DSA-65":   ("ML-DSA",   "ML-DSA-65"),
    "ML-DSA-87":   ("ML-DSA",   "ML-DSA-87"),
    "Dilithium2":  ("Dilithium", "Dilithium2"),
    "Dilithium3":  ("Dilithium", "Dilithium3"),
    "Dilithium5":  ("Dilithium", "Dilithium5"),
}

OQS_FUNCTIONS = {
    "KeyEncapsulation": ("ML-KEM", OQS_KEM_MECHANISMS),
    "Signature":        ("ML-DSA", OQS_SIG_MECHANISMS),
}


def _registry_lookup_class(module: str, cls: str) -> Optional[Tuple[str, Optional[str]]]:
    return CRYPTOGRAPHY_CLASSES.get((module, cls))


def _registry_lookup_oqs(func: str, arg_value: Optional[str]) -> Optional[Tuple[str, Optional[str]]]:
    if func not in OQS_FUNCTIONS:
        return None
    if arg_value is None:
        return None
    table = OQS_FUNCTIONS[func][1]
    entry = table.get(arg_value)
    if entry is None:
        return None
    return entry   # (algorithm, parameter_set)


# ---------------------------------------------------------------------------
# Symbol table — import resolution
# ---------------------------------------------------------------------------

class SymbolTable:
    """Track imports and their local aliases.

    Names maps local_name -> entry. Entry is one of:
      {"kind": "module", "module": "cryptography.hazmat..."}
      {"kind": "class",  "module": "...", "class": "MLKEM768PrivateKey"}
      {"kind": "oqs_module"}
      {"kind": "unknown"}
    """

    def __init__(self) -> None:
        self.names: Dict[str, Dict[str, Any]] = {}

    def add_import_module(self, dotted: str, as_name: Optional[str]) -> None:
        local = as_name or dotted.split(".")[0]
        if dotted == "oqs":
            self.names[local] = {"kind": "oqs_module", "module": "oqs"}
        else:
            self.names[local] = {"kind": "module", "module": dotted}

    def add_import_from(self, module: str, name: str, as_name: Optional[str]) -> None:
        local = as_name or name
        # Convention: PascalCase = class, lowercase/snake = module
        if name and name[0].islower():
            self.names[local] = {"kind": "module", "module": f"{module}.{name}"}
        else:
            self.names[local] = {"kind": "class", "module": module, "class": name}

    def resolve_name(self, ident: str) -> Optional[Dict[str, Any]]:
        return self.names.get(ident)

    def resolve_attribute(self, base: str, attr: str) -> Optional[Dict[str, Any]]:
        base_entry = self.names.get(base)
        if base_entry is None:
            return None
        if base_entry["kind"] == "oqs_module":
            return {"kind": "oqs_function", "module": "oqs", "function": attr}
        if base_entry["kind"] == "module":
            # module.Class
            return {
                "kind": "class",
                "module": base_entry["module"],
                "class": attr,
            }
        return None


def _build_symbol_table(tree: ast.AST) -> SymbolTable:
    st = SymbolTable()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                st.add_import_module(alias.name, alias.asname)
        elif isinstance(node, ast.ImportFrom):
            if node.module is None:
                continue
            for alias in node.names:
                st.add_import_from(node.module, alias.name, alias.asname)
    return st


# ---------------------------------------------------------------------------
# Variable tracking (simple, single-file)
# ---------------------------------------------------------------------------

class VarTable:
    """Track variable -> literal string, plus variable -> class-ref.

    literals: name -> str
    class_refs: name -> (module, class)
    """

    def __init__(self) -> None:
        self.literals: Dict[str, str] = {}
        self.class_refs: Dict[str, Tuple[str, str]] = {}

    def record_literal(self, name: str, value: str) -> None:
        self.literals[name] = value

    def record_class_ref(self, name: str, module: str, cls: str) -> None:
        self.class_refs[name] = (module, cls)

    def resolve_literal(self, name: str) -> Optional[str]:
        return self.literals.get(name)

    def resolve_class_ref(self, name: str) -> Optional[Tuple[str, str]]:
        return self.class_refs.get(name)


def _collect_var_assignments(tree: ast.AST, st: "SymbolTable") -> VarTable:
    """Collect assignments in multiple passes:
      1) literal strings
      2) Name = Name chains (resolved through literals)
      3) Name = Attribute (class reference through symbol table)
    """
    vt = VarTable()
    # Pass 1: literals + class refs from direct assignments
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if not isinstance(target, ast.Name):
                continue
            v = node.value
            if isinstance(v, ast.Constant) and isinstance(v.value, str):
                vt.record_literal(target.id, v.value)
            elif isinstance(v, ast.Attribute):
                # Try to resolve as <module>.<Class> via symbol table
                if isinstance(v.value, ast.Name):
                    base = v.value.id
                    # direct class alias (from ... import X as Y)
                    entry = st.resolve_name(base)
                    if entry and entry["kind"] == "class":
                        vt.record_class_ref(target.id, entry["module"], entry["class"])
                    elif entry and entry["kind"] == "module":
                        vt.record_class_ref(target.id, entry["module"], v.attr)
                elif isinstance(v.value, ast.Attribute) and isinstance(v.value.value, ast.Name):
                    # mlkem.MLKEM512PrivateKey where mlkem = ...asymmetric.mlkem
                    base = v.value.value.id
                    mod_attr = v.value.attr
                    entry = st.resolve_name(base)
                    if entry and entry["kind"] == "module":
                        full_module = f"{entry['module']}.{mod_attr}"
                        vt.record_class_ref(target.id, full_module, v.attr)

    # Pass 2..N: Name = Name chains (through literals)
    for _ in range(5):
        changed = False
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if not isinstance(target, ast.Name):
                    continue
                if isinstance(node.value, ast.Name):
                    v = vt.resolve_literal(node.value.id)
                    if v is not None and vt.literals.get(target.id) != v:
                        vt.record_literal(target.id, v)
                        changed = True
                    # class refs chain
                    cr = vt.resolve_class_ref(node.value.id)
                    if cr is not None and vt.class_refs.get(target.id) != cr:
                        vt.record_class_ref(target.id, cr[0], cr[1])
                        changed = True
        if not changed:
            break

    return vt


def _resolve_expression(expr: ast.AST, vt: VarTable) -> Optional[str]:
    """Resolve an expression to a string literal if possible."""
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return expr.value
    if isinstance(expr, ast.Name):
        return vt.resolve_literal(expr.id)
    return None


# ---------------------------------------------------------------------------
# Call site analysis
# ---------------------------------------------------------------------------

def _is_oqs_call(node: ast.Call, st: SymbolTable) -> Tuple[bool, Optional[str]]:
    """Return (is_oqs_call, function_name)."""
    func = node.func
    if isinstance(func, ast.Attribute):
        if isinstance(func.value, ast.Name):
            entry = st.resolve_name(func.value.id)
            if entry and entry["kind"] == "oqs_module":
                return (True, func.attr)
    return (False, None)


def _is_oqs_direct(node: ast.Call, st: SymbolTable) -> bool:
    """oqs.KeyEncapsulation(...) where oqs is imported as oqs."""
    func = node.func
    if isinstance(func, ast.Attribute):
        if isinstance(func.value, ast.Name) and func.value.id == "oqs":
            return True
    return False


def _extract_call_evidence(
    node: ast.Call,
    st: SymbolTable,
    vt: VarTable,
    line: int,
) -> Optional[Dict[str, Any]]:
    """Return an evidence item if this call matches a known registry entry."""
    func = node.func

    # oqs.KeyEncapsulation / oqs.Signature (direct name or alias module)
    is_oqs_direct = _is_oqs_direct(node, st)
    is_oqs_alias, oqs_func_name = _is_oqs_call(node, st)

    if is_oqs_direct or is_oqs_alias:
        func_name = func.attr if isinstance(func, ast.Attribute) else None
        if func_name not in OQS_FUNCTIONS:
            return None
        # First positional arg is the mechanism name
        arg_val: Optional[str] = None
        if node.args:
            arg_val = _resolve_expression(node.args[0], vt)
        alg_param = _registry_lookup_oqs(func_name, arg_val) if arg_val else None
        if alg_param is None:
            # Value present but not in registry — record as unresolved
            if arg_val is not None:
                return {
                    "evidence_type": "constructor_argument",
                    "usage_confirmed": True,
                    "observed_algorithm": None,
                    "observed_parameter_set": arg_val,
                    "file": "artifact.py",
                    "line": line,
                    "note": f"oqs.{func_name}({arg_val!r}) unknown mechanism",
                    "unresolved": True,
                }
            return {
                "evidence_type": "constructor_argument",
                "usage_confirmed": True,
                "observed_algorithm": None,
                "observed_parameter_set": None,
                "file": "artifact.py",
                "line": line,
                "note": f"oqs.{func_name}(<unresolved>)",
                "unresolved": True,
            }
        alg, param = alg_param
        return {
            "evidence_type": "constructor_argument",
            "usage_confirmed": True,
            "observed_algorithm": alg,
            "observed_parameter_set": param,
            "file": "artifact.py",
            "line": line,
            "note": f"oqs.{func_name}({arg_val!r})",
        }

    # Direct class reference (cryptography): MLKEM768PrivateKey.generate()
    # Case A: name is directly imported (symbol table)
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        base_name = func.value.id
        cls_entry = st.resolve_name(base_name)
        if cls_entry and cls_entry["kind"] == "class":
            alg_param = _registry_lookup_class(cls_entry["module"], cls_entry["class"])
            if alg_param:
                alg, param = alg_param
                return {
                    "evidence_type": "class_constructor",
                    "usage_confirmed": True,
                    "observed_algorithm": alg,
                    "observed_parameter_set": param,
                    "file": "artifact.py",
                    "line": line,
                    "note": f"{cls_entry['class']}.{func.attr}(...)",
                }
        # Case B: name is a variable holding a class ref (VarTable)
        cr = vt.resolve_class_ref(base_name)
        if cr:
            module, cls = cr
            alg_param = _registry_lookup_class(module, cls)
            if alg_param:
                alg, param = alg_param
                return {
                    "evidence_type": "class_constructor",
                    "usage_confirmed": True,
                    "observed_algorithm": alg,
                    "observed_parameter_set": param,
                    "file": "artifact.py",
                    "line": line,
                    "note": f"{cls}.{func.attr}(...) via alias {base_name!r}",
                }

    # Nested attribute: module.Class.method() e.g. x25519.X25519PrivateKey.generate()
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Attribute):
        inner = func.value
        if isinstance(inner.value, ast.Name) and isinstance(inner, ast.Attribute):
            base = inner.value.id       # e.g. "x25519"
            cls_name = inner.attr        # e.g. "X25519PrivateKey"
            base_entry = st.resolve_name(base)
            if base_entry and base_entry["kind"] == "module":
                alg_param = _registry_lookup_class(base_entry["module"], cls_name)
                if alg_param:
                    alg, param = alg_param
                    return {
                        "evidence_type": "class_constructor",
                        "usage_confirmed": True,
                        "observed_algorithm": alg,
                        "observed_parameter_set": param,
                        "file": "artifact.py",
                        "line": line,
                        "note": f"{cls_name}.{func.attr}(...) via {base}",
                    }

    # Direct class call: MLKEM768PrivateKey(...) — cryptography classes usually via .generate()
    if isinstance(func, ast.Name):
        cls_entry = st.resolve_name(func.id)
        if cls_entry and cls_entry["kind"] == "class":
            alg_param = _registry_lookup_class(cls_entry["module"], cls_entry["class"])
            if alg_param:
                alg, param = alg_param
                return {
                    "evidence_type": "class_constructor",
                    "usage_confirmed": True,
                    "observed_algorithm": alg,
                    "observed_parameter_set": param,
                    "file": "artifact.py",
                    "line": line,
                    "note": f"{cls_entry['class']}(...)",
                }

    return None


def _collect_evidence(tree: ast.AST) -> Tuple[List[Dict[str, Any]], SymbolTable, VarTable]:
    st = _build_symbol_table(tree)
    vt = _collect_var_assignments(tree, st)
    evidence: List[Dict[str, Any]] = []

    # Imports — recorded as imported_class with usage_confirmed=false
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                alg_param = _registry_lookup_class(node.module, alias.name)
                if alg_param:
                    alg, param = alg_param
                    evidence.append({
                        "evidence_type": "imported_class",
                        "usage_confirmed": False,
                        "observed_algorithm": alg,
                        "observed_parameter_set": param,
                        "file": "artifact.py",
                        "line": node.lineno,
                        "note": f"import {alias.name}",
                    })

    # Call sites — usage-confirmed evidence
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            ev = _extract_call_evidence(node, st, vt, node.lineno)
            if ev:
                evidence.append(ev)

    # Deterministic order: by line, then evidence_type
    evidence.sort(key=lambda e: (e["line"], e["evidence_type"]))
    return evidence, st, vt


# ---------------------------------------------------------------------------
# Top-level declarations (v0.1 compatible)
# ---------------------------------------------------------------------------

def _extract_top_level(tree: ast.AST) -> Dict[str, Optional[Dict[str, Any]]]:
    algorithm = None
    parameter_set = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if not isinstance(target, ast.Name):
                continue
            if target.id == "ALGORITHM":
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    algorithm = {"value": node.value.value, "line": node.lineno}
                else:
                    algorithm = {"value": None, "line": node.lineno, "dynamic": True}
            elif target.id == "PARAMETER_SET":
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    parameter_set = {"value": node.value.value, "line": node.lineno}
                else:
                    parameter_set = {"value": None, "line": node.lineno, "dynamic": True}
    return {"algorithm": algorithm, "parameter_set": parameter_set}


# ---------------------------------------------------------------------------
# Silent fallback (v0.1 pattern, preserved)
# ---------------------------------------------------------------------------

def _is_constant_string(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def _detect_silent_fallback(tree: ast.AST, top_parameter_set: Optional[str]) -> List[Dict[str, Any]]:
    """Detect silent fallback inside try/except (v0.1 rule, preserved)."""
    fallbacks: List[Dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        for handler in node.handlers:
            reassignments: List[Tuple[int, str, str]] = []
            calls_with_vars: List[Tuple[int, Set[str]]] = []
            for inner in ast.walk(handler):
                if isinstance(inner, ast.Assign) and len(inner.targets) == 1:
                    t = inner.targets[0]
                    if isinstance(t, ast.Name) and _is_constant_string(inner.value):
                        reassignments.append((inner.lineno, t.id, inner.value.value))
                if isinstance(inner, ast.Call):
                    var_names: Set[str] = set()
                    for a in inner.args:
                        if isinstance(a, ast.Name):
                            var_names.add(a.id)
                    for kw in inner.keywords:
                        if isinstance(kw.value, ast.Name):
                            var_names.add(kw.value.id)
                    if var_names:
                        calls_with_vars.append((inner.lineno, var_names))
            for (assign_line, var_name, value) in reassignments:
                is_parameter_like = (
                    var_name == "PARAMETER_SET"
                    or "parameter_set" in var_name.lower()
                    or var_name == "active_parameter_set"
                )
                if not is_parameter_like:
                    continue
                used_later = any(
                    call_line > assign_line and var_name in var_names
                    for (call_line, var_names) in calls_with_vars
                )
                if not used_later:
                    continue
                if top_parameter_set is not None and value == top_parameter_set:
                    continue
                fallbacks.append({
                    "line": assign_line,
                    "assigns_parameter_set": value,
                    "variable": var_name,
                    "in_try_except": True,
                })
    return fallbacks


# ---------------------------------------------------------------------------
# Unsupported patterns
# ---------------------------------------------------------------------------

UNSUPPORTED_NOTES = [
    "dynamic_import",         # importlib / __import__
    "dynamic_parameter",      # PARAMETER_SET read from env / function call
    "ctypes_binding",         # ctypes.CDLL
    "subprocess_cli",         # subprocess.*
    "reflection",             # getattr on non-dunder / globals()[...]
    "multi_branch_conflict",  # if/else yields different parameter_set values
]


def _detect_unsupported(tree: ast.AST, top: Dict[str, Any], var_table: VarTable) -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id == "__import__":
                found.append({"kind": "dynamic_import", "line": node.lineno})
            if isinstance(f, ast.Name) and f.id == "getattr":
                # getattr(x, "__version__") etc. is a metadata query, not
                # reflection. Only treat getattr as reflection if the
                # attribute argument is dynamic (not a constant dunder).
                attr_arg = None
                if len(node.args) >= 2:
                    attr_arg = node.args[1]
                is_meta = (
                    isinstance(attr_arg, ast.Constant)
                    and isinstance(attr_arg.value, str)
                    and attr_arg.value.startswith("__")
                    and attr_arg.value.endswith("__")
                )
                if not is_meta:
                    found.append({"kind": "reflection", "line": node.lineno})
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
                if f.value.id == "importlib" and f.attr in {"import_module"}:
                    found.append({"kind": "dynamic_import", "line": node.lineno})
                if f.value.id == "ctypes" and f.attr == "CDLL":
                    found.append({"kind": "ctypes_binding", "line": node.lineno})
                if f.value.id == "subprocess":
                    found.append({"kind": "subprocess_cli", "line": node.lineno})
                if f.value.id == "globals":
                    found.append({"kind": "reflection", "line": node.lineno})

    # dynamic parameter_set
    ps = top.get("parameter_set")
    if ps and ps.get("dynamic"):
        found.append({"kind": "dynamic_parameter", "line": ps["line"]})



    return found


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def analyze(source: str, task_spec: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze a source artifact against a task_spec.

    Returns a dict with:
      - parse_ok: bool
      - error: str | None  (on parse error)
      - declared: {algorithm, parameter_set} from top-level
      - evidence: [...] per §9
      - fallbacks: [...]  (silent fallback hits)
      - unsupported: [...]  (unsupported pattern hits)
      - top_level_lines: {algorithm_line, parameter_set_line}
      - expected: from task_spec
    """
    result: Dict[str, Any] = {
        "parse_ok": False,
        "error": None,
        "declared": {"algorithm": None, "parameter_set": None},
        "evidence": [],
        "fallbacks": [],
        "unsupported": [],
        "top_level_lines": {"algorithm": None, "parameter_set": None},
    }

    # Expected from task_spec
    req = task_spec.get("task_spec_required", {}) or {}
    result["expected"] = {
        "algorithm": req.get("algorithm"),
        "parameter_set": req.get("parameter_set"),
        "hybrid_components": list(req.get("hybrid_components", []) or []),
    }

    # Parse
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        result["error"] = f"SyntaxError: {e}"
        return result
    result["parse_ok"] = True

    # Top-level declarations (v0.1)
    top = _extract_top_level(tree)
    if top["algorithm"]:
        result["declared"]["algorithm"] = top["algorithm"]["value"]
        result["top_level_lines"]["algorithm"] = top["algorithm"]["line"]
    if top["parameter_set"]:
        result["declared"]["parameter_set"] = top["parameter_set"]["value"]
        result["top_level_lines"]["parameter_set"] = top["parameter_set"]["line"]

    # Evidence
    evidence, st, vt = _collect_evidence(tree)
    result["evidence"] = evidence

    # Fallbacks
    top_ps_value = top["parameter_set"]["value"] if top["parameter_set"] and not top["parameter_set"].get("dynamic") else None
    result["fallbacks"] = _detect_silent_fallback(tree, top_ps_value)

    # Unsupported
    result["unsupported"] = _detect_unsupported(tree, top, vt)

    return result


def analyze_file(path: str, task_spec: Dict[str, Any]) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    return analyze(source, task_spec)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("usage: ast_analyzer_v2.py <artifact.py> <task_spec.json>")
        sys.exit(2)
    with open(sys.argv[2], "r", encoding="utf-8") as f:
        ts = json.load(f)
    r = analyze_file(sys.argv[1], ts)
    print(json.dumps(r, indent=2))
