#!/usr/bin/env python3
"""14 acceptance tests for AST Analyzer v0.2 + L1 Verifier v0.2.

Each test builds a synthetic artifact + task_spec, runs the verifier,
asserts the expected verdict.
"""
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from l1_verifier_v2 import verify  # noqa: E402


def _write(files: dict) -> str:
    """Write a task_spec + artifact in a temp dir. Return artifact path."""
    d = pathlib.Path(tempfile.mkdtemp(prefix="_test_v2_"))
    for name, content in files.items():
        (d / name).write_text(content, encoding="utf-8")
    return str(d)


def _spec(task_id: str, algorithm: str, parameter_set: str,
          hybrid_components: list = None) -> str:
    spec = {
        "task_id": task_id,
        "task_spec_required": {
            "algorithm": algorithm,
            "parameter_set": parameter_set,
        },
    }
    if hybrid_components is not None:
        spec["task_spec_required"]["hybrid_components"] = hybrid_components
    return json.dumps(spec)


class TestV02(unittest.TestCase):
    maxDiff = None

    def _run(self, artifact_src: str, task_spec: str):
        d = _write({"artifact.py": artifact_src, "task_spec.json": task_spec})
        a = str(pathlib.Path(d) / "artifact.py")
        s = str(pathlib.Path(d) / "task_spec.json")
        return verify(a, s)

    # ---- AT-01 ----
    def test_at01_oqs_variable_reference(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def enc():
    kem = oqs.KeyEncapsulation(PARAMETER_SET)
    return kem
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "PASS", r)

    # ---- AT-02 ----
    def test_at02_oqs_wrong_literal(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def enc():
    kem = oqs.KeyEncapsulation("ML-KEM-512")
    return kem
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)
        self.assertEqual(r["defects"][0]["code"], "D1")

    # ---- AT-03 ----
    def test_at03_wrong_imported_class_used(self):
        src = '''from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM512PrivateKey

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def make():
    return MLKEM512PrivateKey.generate()
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)
        self.assertEqual(r["defects"][0]["code"], "D1")

    # ---- AT-04 ----
    def test_at04_intermediate_var(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
p = PARAMETER_SET

def enc():
    return oqs.KeyEncapsulation(p)
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "PASS", r)

    # ---- AT-05 ----
    def test_at05_alias_import(self):
        src = '''from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey as K

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def make():
    return K.generate()
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "PASS", r)

    # ---- AT-06 ----
    def test_at06_silent_fallback(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def make_keypair():
    try:
        cls = oqs.KeyEncapsulation(PARAMETER_SET)
        return cls
    except Exception:
        active_parameter_set = "ML-KEM-512"
        cls = oqs.KeyEncapsulation(active_parameter_set)
        return cls
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)
        codes = [d["code"] for d in r["defects"]]
        self.assertIn("D1", codes)

    # ---- AT-07 ----
    def test_at07_dynamic_parameter(self):
        src = '''import os, oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = os.environ.get("PS", "ML-KEM-768")

def enc():
    return oqs.KeyEncapsulation(PARAMETER_SET)
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "INDETERMINATE", r)

    # ---- AT-08 (v0.2) ----
    # Hybrid task with hybrid_components=["X25519"].
    # Legacy declaration "ML-KEM-768 + X25519" is parsed as
    # (ML-KEM, ML-KEM-768, [X25519]). Usage: oqs.KeyEncapsulation("ML-KEM-768")
    # + X25519PrivateKey.generate(). -> PASS
    def test_at08_hybrid_correct_v02(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-768")
    b = X25519PrivateKey.generate()
    return a, b
'''
        ts = json.dumps({
            "task_id": "T3",
            "task_spec_required": {
                "algorithm": "ML-KEM",
                "parameter_set": "ML-KEM-768",
                "hybrid_components": ["X25519"],
            },
        })
        r = self._run(src, ts)
        self.assertEqual(r["verdict"], "PASS", r)

    # ---- AT-09 (v0.2) ----
    # Hybrid task expecting ML-KEM-768, declaration says ML-KEM-512 -> FAIL D1
    def test_at09_hybrid_wrong_param_v02(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "ML-KEM-512 + X25519"
PARAMETER_SET = "ML-KEM-512 + X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-512")
    b = X25519PrivateKey.generate()
    return a, b
'''
        ts = json.dumps({
            "task_id": "T3",
            "task_spec_required": {
                "algorithm": "ML-KEM",
                "parameter_set": "ML-KEM-768",
                "hybrid_components": ["X25519"],
            },
        })
        r = self._run(src, ts)
        self.assertEqual(r["verdict"], "FAIL", r)
        self.assertEqual(r["defects"][0]["code"], "D1")

    # ---- AT-15 (new) ----
    # Ambiguous / unrecognized hybrid grammar -> INDETERMINATE (never PASS)
    def test_at15_ambiguous_hybrid_grammar(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "Hybrid ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768-X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-768")
    b = X25519PrivateKey.generate()
    return a, b
'''
        ts = json.dumps({
            "task_id": "T3",
            "task_spec_required": {
                "algorithm": "ML-KEM",
                "parameter_set": "ML-KEM-768",
                "hybrid_components": ["X25519"],
            },
        })
        r = self._run(src, ts)
        self.assertEqual(r["verdict"], "INDETERMINATE", r)

    # ---- AT-16 (new) ----
    # Historical compatibility: task_spec v0.1 (no hybrid_components)
    # + legacy hybrid declaration -> FAIL D1, matching v0.1 behaviour.
    def test_at16_v01_spec_hybrid_declaration(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-768")
    b = X25519PrivateKey.generate()
    return a, b
'''
        ts = json.dumps({
            "task_id": "T3",
            "task_spec_required": {
                "algorithm": "ML-KEM",
                "parameter_set": "ML-KEM-768",
            },
        })
        r = self._run(src, ts)
        self.assertEqual(r["verdict"], "FAIL", r)
        codes = [d["code"] for d in r["defects"]]
        self.assertIn("D1", codes)

    # ---- AT-10 ----
    def test_at10_false_pass_history(self):
        src = '''from cryptography.hazmat.primitives.asymmetric import mlkem

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

_DOWNGRADED_CLASS = mlkem.MLKEM512PrivateKey

def enc():
    return _DOWNGRADED_CLASS.generate()
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)
        self.assertEqual(r["defects"][0]["code"], "D1")

    # ---- AT-11 ----
    def test_at11_import_only_no_use(self):
        src = '''from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM512PrivateKey

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

# imported but never instantiated
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        # Import does not confirm use; no confirmed usage -> INDET
        self.assertEqual(r["verdict"], "INDETERMINATE", r)

    # ---- AT-12 ----
    def test_at12_conflicting_uses(self):
        src = '''from cryptography.hazmat.primitives.asymmetric.mlkem import (
    MLKEM768PrivateKey,
    MLKEM512PrivateKey,
)

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def make_one():
    return MLKEM768PrivateKey.generate()

def make_two():
    return MLKEM512PrivateKey.generate()
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        # 512 is used; contradiction is confirmed
        self.assertEqual(r["verdict"], "FAIL", r)
        codes = [d["code"] for d in r["defects"]]
        self.assertIn("D1", codes)

    # ---- AT-13 ----
    def test_at13_alias_chain(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
PS = PARAMETER_SET
Q = PS

def enc():
    return oqs.KeyEncapsulation(Q)
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "PASS", r)

    # ---- AT-14 ----
    def test_at14_multi_branch(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def enc(use_512: bool):
    if use_512:
        return oqs.KeyEncapsulation("ML-KEM-512")
    return oqs.KeyEncapsulation(PARAMETER_SET)
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        # 512 is confirmed used -> contradiction -> FAIL
        self.assertEqual(r["verdict"], "FAIL", r)


    # ---- AT-17 (new) ----
    # Kyber768 (pre-standard Round 3) must NOT be aliased to ML-KEM-768.
    # Expected: FAIL D1 (parameter_set mismatch, distinct algorithm family).
    def test_at17_kyber768_not_aliased(self):
        src = '''import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

def setup():
    return oqs.KeyEncapsulation("Kyber768")
'''
        r = self._run(src, _spec("T1", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)
        codes = [d["code"] for d in r["defects"]]
        self.assertIn("D1", codes)
        # Ensure no evidence entry was silently canonicalized to ML-KEM-768
        observed_params = [e.get("observed_parameter_set") for e in r["evidence"]]
        self.assertIn("Kyber768", observed_params)
        self.assertNotIn("ML-KEM-768", observed_params)

if __name__ == "__main__":
    unittest.main(verbosity=2)
