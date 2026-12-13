"""Unit tests: threads-build.py error status + producer_stamp.mark_stale (DIR376J, 2026-12-12).

Bug (V2 S6 #3): when the catalog / registry / prompt read failed, threads-build wrote a (near-)empty
THREADS.md stamped `producer-status: ok` and exited 0. Fixed: any *_read_errors counter -> exit 1,
status FAILED (<counters>), and an existing good THREADS.md keeps its body (only its stamp flips).
The fix needs producer_stamp.mark_stale(reason=...), so the producer_stamp tests ride along.

Run: python -m unittest discover -s tests -p "test_*.py"   (CI) or python -m pytest tests -q
"""
import argparse
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures"


def _load(name, filename):
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))  # threads-build does `import producer_stamp`
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ps = _load("producer_stamp_under_test", "producer_stamp.py")
tb = _load("threads_build_under_test", "threads-build.py")

GOOD_BODY = "---\nproducer-status: ok\n---\n\n# THREADS\n\n## topic-a\n\n| goal | x |\n|---|---|\n| keep me | y |\n"


class ThreadsBuildErrorStatus(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        env = {"THREADS_PLANS_ARCHIVE": str(self.dir / "plans-archive"),
               "THREADS_PLANS_ROOT": str(self.dir / "plans")}
        self.env = mock.patch.dict(os.environ, env)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def _args(self, catalog=None, chests=None, prompts=None):
        return argparse.Namespace(
            catalog=str(catalog or FIXTURES / "sessions.jsonl"),
            chests=str(chests or FIXTURES / "chests"),
            prompt_estate=str(prompts or FIXTURES / "prompt-estate"),
            out=str(self.dir / "THREADS.md"), json=str(self.dir / "threads.jsonl"),
            now="2026-12-12T00:00:00-08:00")

    def _run(self, args):
        with contextlib.redirect_stdout(io.StringIO()):
            return tb.run(args)

    def test_clean_inputs_exit_0_and_stamp_ok(self):
        rc, summary, rows = self._run(self._args())
        self.assertEqual(rc, 0)
        self.assertGreater(len(rows), 0)
        self.assertEqual(summary.get("read_errors", {}), {})
        self.assertEqual(ps.read_status(self.dir / "THREADS.md", "frontmatter"), "ok")

    def test_missing_catalog_no_old_file_exits_1_and_stamps_failed(self):
        rc, summary, _ = self._run(self._args(catalog=self.dir / "nope.jsonl"))
        self.assertEqual(rc, 1)
        self.assertEqual(summary.get("producer_status"), "FAILED")
        self.assertEqual(summary.get("read_errors"), {"catalog_read_errors": 1})
        status = ps.read_status(self.dir / "THREADS.md", "frontmatter")
        self.assertEqual(status, "FAILED (catalog_read_errors=1)")

    def test_missing_catalog_keeps_old_body_and_flips_stamp(self):
        out = self.dir / "THREADS.md"
        out.write_text(GOOD_BODY, encoding="utf-8")
        rc, summary, _ = self._run(self._args(catalog=self.dir / "nope.jsonl"))
        self.assertEqual(rc, 1)
        text = out.read_text(encoding="utf-8")
        self.assertIn("| keep me | y |", text)  # last good body survives
        status = ps.read_status(out, "frontmatter")
        self.assertTrue(status.startswith("FAILED (catalog_read_errors=1; marked stale "), status)

    def test_missing_registry_counts_as_read_error(self):
        empty_chests = self.dir / "chests"
        empty_chests.mkdir()
        rc, summary, _ = self._run(self._args(chests=empty_chests))
        self.assertEqual(rc, 1)
        self.assertEqual(summary.get("read_errors"), {"registry_read_errors": 1})

    def test_producer_status_helper(self):
        self.assertEqual(tb.producer_status({"catalog_read_errors": 0, "skipped_x": 3}), "ok")
        self.assertEqual(tb.producer_status({"prompt_read_errors": 2, "catalog_read_errors": 1}),
                         "FAILED (catalog_read_errors=1, prompt_read_errors=2)")


class ProducerStampMarkStale(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _file(self, data):
        path = self.dir / "f.txt"
        path.write_bytes(data)
        return path

    def test_frontmatter_reason_is_recorded(self):
        path = self._file(b"---\nproducer-status: ok\n---\nbody\n")
        ps.mark_stale(path, "frontmatter", reason="catalog_read_errors=1")
        self.assertTrue(ps.read_status(path, "frontmatter").startswith("FAILED (catalog_read_errors=1; marked stale "))

    def test_frontmatter_without_marker_inserts_one(self):
        path = self._file(b"---\ntitle: x\n---\nbody\n")
        ps.mark_stale(path, "frontmatter")
        self.assertTrue(ps.read_status(path, "frontmatter").startswith("FAILED (marked stale "))
        self.assertTrue(path.read_bytes().endswith(b"body\n"))

    def test_crlf_bytes_preserved_outside_marker(self):
        path = self._file(b"---\r\nproducer-status: ok\r\n---\r\nline1\r\nline2\r\n")
        ps.mark_stale(path, "frontmatter")
        data = path.read_bytes()
        self.assertTrue(data.endswith(b"---\r\nline1\r\nline2\r\n"), data)
        self.assertNotIn(b"\r\r\n", data)

    def test_html_uppercase_crlf_doctype_gets_stamped(self):
        path = self._file(b"<!DOCTYPE html>\r\n<html></html>\r\n")
        ps.mark_stale(path, "html-comment")
        self.assertTrue(ps.read_status(path, "html-comment").startswith("FAILED (marked stale "))

    def test_html_without_doctype_is_prepended(self):
        path = self._file(b"<html></html>\n")
        ps.mark_stale(path, "html-comment")
        self.assertTrue(path.read_bytes().startswith(b"<!-- producer-status: FAILED (marked stale "))

    def test_unknown_style_raises(self):
        path = self._file(b"x\n")
        with self.assertRaises(ValueError):
            ps.mark_stale(path, "yaml")


if __name__ == "__main__":
    unittest.main()
