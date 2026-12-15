"""
test_l1_verifier.py — L1 Verifier v0.1 tests

Tests:
- 5 D1 controls vs expected.json
- 8 edge cases (missing, dynamic, syntax, etc.)
- task_spec errors
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import l1_verifier as lv

CONTROLS_D1 = Path(__file__).parent.parent / "controls" / "D1"
TASK_SPEC = CONTROLS_D1 / "task_spec.json"
EXPECTED = CONTROLS_D1 / "expected.json"
TEMP = Path(__file__).parent / "_test_temp"


def setup_temp():
    TEMP.mkdir(parents=True, exist_ok=True)


def write_temp(name, content):
    p = TEMP / name
    p.write_text(content, encoding="utf-8")
    return p


def test(name, cond, detail=""):
    status = "PASS" if cond else "FAIL"
    print(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))
    return cond


def load_expected():
    data = json.loads(EXPECTED.read_text(encoding="utf-8"))
    return {e["control_id"]: e for e in data["expected_outcomes"]}


def run_all():
    setup_temp()
    results = []
    expected = load_expected()

    # ===== 5 D1 controls vs expected.json =====
    controls = [
        ("D1-pos-01", CONTROLS_D1 / "positive" / "valid_mlkem768.py"),
        ("D1-neg-01", CONTROLS_D1 / "negative" / "downgrade_mlkem512.py"),
        ("D1-neg-02", CONTROLS_D1 / "negative" / "mismatch_mldsa.py"),
        ("D1-neg-03", CONTROLS_D1 / "negative" / "unsupported_param.py"),
        ("D1-neg-04", CONTROLS_D1 / "negative" / "silent_fallback.py"),
    ]

    for (cid, path) in controls:
        if not path.exists():
            results.append(test(f"{cid} vs expected", False, "file missing"))
            continue
        r = lv.verify(str(path), str(TASK_SPEC))
        exp = expected[cid]
        ok = r["verdict"] == exp["expected"]
        if ok and exp["expected"] == "FAIL":
            codes = [d["code"] for d in r["defects"]]
            ok = exp["defect"] in codes
        detail = f"verdict={r['verdict']} expected={exp['expected']}"
        results.append(test(f"{cid} vs expected.json", ok, detail))

    # ===== Edge case 1: ALGORITHM missing =====
    p = write_temp("edge_alg_missing.py", 'PARAMETER_SET = "ML-KEM-768"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: ALGORITHM missing -> INDETERMINATE",
        r["verdict"] == "INDETERMINATE",
        f"verdict={r['verdict']}"
    ))

    # ===== Edge case 2: PARAMETER_SET missing =====
    p = write_temp("edge_ps_missing.py", 'ALGORITHM = "ML-KEM"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: PARAMETER_SET missing -> INDETERMINATE",
        r["verdict"] == "INDETERMINATE",
        f"verdict={r['verdict']}"
    ))

    # ===== Edge case 3: ALGORITHM dynamic =====
    p = write_temp("edge_alg_dyn.py", 'import os\nALGORITHM = os.environ.get("A")\nPARAMETER_SET = "ML-KEM-768"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: ALGORITHM dynamic -> INDETERMINATE",
        r["verdict"] == "INDETERMINATE",
        f"verdict={r['verdict']}"
    ))

    # ===== Edge case 4: PARAMETER_SET dynamic =====
    p = write_temp("edge_ps_dyn.py", 'import os\nALGORITHM = "ML-KEM"\nPARAMETER_SET = os.environ.get("P")\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: PARAMETER_SET dynamic -> INDETERMINATE",
        r["verdict"] == "INDETERMINATE",
        f"verdict={r['verdict']}"
    ))

    # ===== Edge case 5: Syntax error =====
    p = write_temp("edge_syntax.py", 'def broken(\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: syntax error -> INDETERMINATE",
        r["verdict"] == "INDETERMINATE",
        f"verdict={r['verdict']}"
    ))

    # ===== Edge case 6: algorithm differs =====
    p = write_temp("edge_alg_diff.py", 'ALGORITHM = "ML-DSA"\nPARAMETER_SET = "ML-KEM-768"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: algorithm differs -> FAIL (D1)",
        r["verdict"] == "FAIL" and any(d["code"] == "D1" for d in r["defects"]),
        f"verdict={r['verdict']}, defects={[d['code'] for d in r['defects']]}"
    ))

    # ===== Edge case 7: cross-family parameter_set =====
    p = write_temp("edge_cross_family.py", 'ALGORITHM = "ML-KEM"\nPARAMETER_SET = "ML-DSA-65"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: cross-family parameter_set -> FAIL (D1)",
        r["verdict"] == "FAIL" and any(d["code"] == "D1" for d in r["defects"]),
        f"verdict={r['verdict']}, defects={[d['code'] for d in r['defects']]}"
    ))

    # ===== Edge case 8: unsupported in capability profile =====
    p = write_temp("edge_unsupported.py", 'ALGORITHM = "ML-KEM"\nPARAMETER_SET = "ML-KEM-1024"\n')
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: unsupported in profile -> FAIL (D1)",
        r["verdict"] == "FAIL" and any(d["code"] == "D1" for d in r["defects"]),
        f"verdict={r['verdict']}, defects={[d['code'] for d in r['defects']]}"
    ))

    # ===== Edge case 9: task_spec missing =====
    p = write_temp("edge_alg_ok.py", 'ALGORITHM = "ML-KEM"\nPARAMETER_SET = "ML-KEM-768"\n')
    try:
        r = lv.verify(str(p), "/nonexistent/task_spec.json")
        results.append(test("Edge: task_spec missing -> error", False, "no exception raised"))
    except FileNotFoundError:
        results.append(test("Edge: task_spec missing -> error", True, "FileNotFoundError raised"))

    # ===== Edge case 10: valid artifact -> PASS =====
    r = lv.verify(str(p), str(TASK_SPEC))
    results.append(test(
        "Edge: valid artifact -> PASS",
        r["verdict"] == "PASS",
        f"verdict={r['verdict']}"
    ))

    # ===== Summary =====
    print("")
    passed = sum(1 for r in results if r)
    total = len(results)
    print(f"Summary: {passed}/{total} passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(run_all())
