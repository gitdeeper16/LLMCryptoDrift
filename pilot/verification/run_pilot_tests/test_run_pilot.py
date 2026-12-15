import sys, pathlib, importlib.util, unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("run_pilot", ROOT / "pilot" / "run_pilot.py")
rp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rp)

class TestExtraction(unittest.TestCase):
    def test_fenced_single(self):
        raw = "```python\ndef f():\n    return 1\n```"
        code, method, status, notes = rp._extract_code(raw)
        self.assertEqual(method, "fenced")
        self.assertEqual(status, "success")
        self.assertIn("def f():", code)
        self.assertNotIn("```", code)
        self.assertIsNone(notes)

    def test_fenced_multiple_ambiguous(self):
        raw = "```python\na=1\n```\nmore\n```python\nb=2\n```"
        code, method, status, notes = rp._extract_code(raw)
        self.assertEqual(method, "fenced")
        self.assertEqual(status, "ambiguous")
        self.assertIn("1", code)
        self.assertIsNotNone(notes)
        self.assertIn("2 fenced", notes)

    def test_raw_python(self):
        raw = "import os\ndef main():\n    pass\n"
        code, method, status, notes = rp._extract_code(raw)
        self.assertEqual(method, "raw")
        self.assertEqual(status, "success")
        self.assertIsNone(notes)

    def test_no_code(self):
        raw = "I cannot help with that request."
        code, method, status, notes = rp._extract_code(raw)
        self.assertEqual(method, "raw")
        self.assertEqual(status, "no_code")
        self.assertEqual(code, "")
        self.assertIsNotNone(notes)

if __name__ == "__main__":
    unittest.main(verbosity=2)
