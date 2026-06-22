import os
import tempfile
import unittest
from pathlib import Path

from linkaudit.audit import (
    STATUS_ABSOLUTE,
    STATUS_BROKEN,
    STATUS_OK,
    audit,
    classify,
)


def make_link(path: Path, target: str) -> None:
    try:
        os.symlink(target, path)
    except (OSError, NotImplementedError) as exc:
        raise unittest.SkipTest(f"symlinks unavailable: {exc}")


class AuditTreeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def test_finds_ok_absolute_and_broken(self):
        (self.root / "data").mkdir()
        (self.root / "data" / "file.txt").write_text("x", encoding="utf-8")
        make_link(self.root / "good", "data/file.txt")
        make_link(self.root / "abs", str(self.root / "data" / "file.txt"))
        make_link(self.root / "gone", "missing/file.txt")

        report = audit(self.root)
        statuses = {Path(record.path).name: record.status for record in report.links}

        self.assertEqual(statuses["good"], STATUS_OK)
        self.assertEqual(statuses["abs"], STATUS_ABSOLUTE)
        self.assertEqual(statuses["gone"], STATUS_BROKEN)

    def test_summary_counts_and_broken_helper(self):
        make_link(self.root / "gone", "nowhere")
        report = audit(self.root)

        self.assertEqual(report.summary()[STATUS_BROKEN], 1)
        self.assertEqual(len(report.broken()), 1)
        self.assertEqual(report.as_dict()["root"], str(self.root.resolve()))

    def test_skip_hidden_directories(self):
        hidden = self.root / ".cache"
        hidden.mkdir()
        make_link(hidden / "gone", "nowhere")
        make_link(self.root / "current", "nowhere")

        names = [Path(r.path).name for r in audit(self.root, skip_hidden=True).links]

        self.assertIn("current", names)
        self.assertNotIn("gone", names)

    def test_depth_is_relative_to_root(self):
        nested = self.root / "a" / "b"
        nested.mkdir(parents=True)
        make_link(nested / "link", "nowhere")

        record = audit(self.root).links[0]

        self.assertEqual(record.depth, 2)

    def test_classify_prefers_broken(self):
        make_link(self.root / "gone", "/no/such/target")

        self.assertEqual(classify(self.root / "gone", "/no/such/target"), STATUS_BROKEN)


if __name__ == "__main__":
    unittest.main()
