import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dicestats.cli import main


class JsonOutputTest(unittest.TestCase):
    def test_json_reports_counts(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["2d6", "--rolls", "40", "--seed", "3", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buffer.getvalue())
        self.assertEqual(payload["rolls"], 40)
        self.assertEqual(sum(payload["counts"].values()), 40)
        self.assertGreaterEqual(payload["min"], 2)
        self.assertLessEqual(payload["max"], 12)


class ErrorHandlingTest(unittest.TestCase):
    def test_bad_notation_exits_two(self):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["6x6", "--rolls", "10"])
        self.assertEqual(code, 2)
        self.assertIn("dicestats:", err.getvalue())

    def test_zero_rolls_is_rejected(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["1d6", "--rolls", "0"])
