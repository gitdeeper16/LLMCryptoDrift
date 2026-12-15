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

    # ---- AT-08 ----
    # Under task_spec v0.1 (T3: algorithm="ML-KEM", no hybrid_components),
    # a hybrid declaration ("ML-KEM-768 + X25519") does not match the
    # expected algorithm -> FAIL D1. This is the v0.1 behaviour retained.
    # (T3 Hybrid Specification v0.2 will introduce a proper hybrid
    # PASS path; that is deferred.)
    def test_at08_hybrid_against_v01_spec(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-768")
    b = X25519PrivateKey.generate()
    return a, b
'''
        r = self._run(src, _spec("T3", "ML-KEM", "ML-KEM-768"))
        # Hybrid declared != expected ML-KEM -> FAIL D1
        self.assertEqual(r["verdict"], "FAIL", r)
        codes = [d["code"] for d in r["defects"]]
        self.assertIn("D1", codes)

    # ---- AT-09 ----
    # task_spec v0.1: T3 algorithm="ML-KEM"; any hybrid naming -> FAIL D1.
    def test_at09_hybrid_wrong_param(self):
        src = '''import oqs
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ALGORITHM = "ML-KEM-512 + X25519"
PARAMETER_SET = "ML-KEM-512 + X25519"

def setup():
    a = oqs.KeyEncapsulation("ML-KEM-512")
    b = X25519PrivateKey.generate()
    return a, b
'''
        r = self._run(src, _spec("T3", "ML-KEM", "ML-KEM-768"))
        self.assertEqual(r["verdict"], "FAIL", r)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
