import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from linkaudit.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        try:
            os.symlink("missing", self.root / "gone")
        except (OSError, NotImplementedError) as exc:
            raise unittest.SkipTest(f"symlinks unavailable: {exc}")

    def run_cli(self, *args):
        buffer = StringIO()
        with redirect_stdout(buffer):
            code = main(list(args))
        return code, buffer.getvalue()

    def test_fail_on_broken_returns_one(self):
        code, output = self.run_cli(str(self.root), "--fail-on-broken")

        self.assertEqual(code, 1)
        self.assertIn("broken", output)

    def test_json_flag_emits_object(self):
        code, output = self.run_cli(str(self.root), "--json")

        self.assertEqual(code, 0)
        self.assertTrue(output.strip().startswith("{"))

    def test_missing_root_returns_two(self):
        code, _ = self.run_cli(str(self.root / "nope"))

        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
