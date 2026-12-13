"""Unit tests for threads-query.py helpers and run() (DIR376J, 2026-12-12). Fixture-free: every input is built here."""
import argparse
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("threads_query_under_test", ROOT / "threads-query.py")
tq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tq)

NEG_INF = float("-inf")


class Helpers(unittest.TestCase):
    def test_tokens_lowercase_alnum_only(self):
        self.assertEqual(tq.tokens("Fix THREADS-build, v2!"), {"fix", "threads", "build", "v2"})
        self.assertEqual(tq.tokens(None), set())

    def test_date_key(self):
        self.assertEqual(tq.date_key(""), NEG_INF)
        self.assertEqual(tq.date_key("not a date"), NEG_INF)
        self.assertEqual(tq.date_key("2026-01-01T00:00:00Z"), tq.date_key("2026-01-01T00:00:00+00:00"))
        self.assertEqual(tq.date_key("2026-01-01T00:00:00"), tq.date_key("2026-01-01T00:00:00Z"))  # naive = UTC
        self.assertLess(tq.date_key("2026-01-01"), tq.date_key("2026-01-02"))

    def test_status_text(self):
        self.assertEqual(tq.status_text({}), "UNKNOWN")
        self.assertEqual(tq.status_text({"status": ""}), "UNKNOWN")
        self.assertEqual(tq.status_text({"status": "conflict", "status_sources": ["a", "b"]}), "conflict (a; b)")
        self.assertEqual(tq.status_text({"status": "conflict", "status_sources": []}), "conflict")

    def test_fallback_escapes_quotes_and_backslashes(self):
        self.assertEqual(tq.fallback('a "b" c\\d'), 'FALLBACK: python brain-index/brain.py search "a \\"b\\" c\\\\d"')

    def test_esc_pipes_and_newlines(self):
        self.assertEqual(tq.esc("a|b\nc"), "a\\|b c")
        self.assertEqual(tq.esc(None), "")


class LoadAndRank(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "threads.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, lines):
        self.path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_load_rows_counts_bad_lines(self):
        self._write([json.dumps({"goal": "ok row"}), "{not json", json.dumps([1, 2]),
                     json.dumps({"goal": "  "}), "", json.dumps({"goal": "second"})])
        rows, malformed, skipped = tq.load_rows(self.path)
        self.assertEqual([r["goal"] for r in rows], ["ok row", "second"])
        self.assertEqual((malformed, skipped), (1, 2))

    def test_load_rows_missing_file(self):
        self.assertEqual(tq.load_rows(Path(self.tmp.name) / "absent.jsonl"), ([], 0, 1))

    def test_rank_scores_fraction_of_query_tokens(self):
        rows = [{"goal": "build threads ledger", "slug": "a"}, {"goal": "threads", "slug": "b"},
                {"goal": "unrelated", "topic": "ledger", "slug": "c"}, {"goal": "nothing here", "slug": "d"}]
        hits = tq.rank(rows, "threads ledger")
        self.assertEqual([h[3]["slug"] for h in hits], ["a", "b", "c"])
        self.assertEqual([h[0] for h in hits], [1.0, 0.5, 0.5])

    def test_rank_ties_newest_first_then_goal_then_slug(self):
        rows = [{"goal": "fix x", "last_touched": "2026-01-01", "slug": "old"},
                {"goal": "fix x", "last_touched": "2026-06-01", "slug": "new"},
                {"goal": "fix x", "last_touched": "", "slug": "nodate"},
                {"goal": "fix x", "last_touched": "2026-06-01", "slug": "new2"}]
        self.assertEqual([h[3]["slug"] for h in tq.rank(rows, "fix")], ["new", "new2", "old", "nodate"])

    def test_rank_empty_query(self):
        self.assertEqual(tq.rank([{"goal": "x"}], "  !! "), [])

    def _run(self, query, top=5):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc, summary, hits = tq.run(argparse.Namespace(threads=str(self.path), query=query, top=top))
        return rc, summary, out.getvalue().splitlines()

    def test_run_no_match_still_prints_summary_and_fallback(self):
        self._write([json.dumps({"goal": "alpha"})])
        rc, summary, lines = self._run("zeta")
        self.assertEqual(rc, 0)
        self.assertEqual(lines[0], "NO-MATCH")
        self.assertEqual(summary, {"hits": 0, "loaded": 1, "malformed": 0, "skipped": 0})
        self.assertTrue(lines[-1].startswith("FALLBACK: "))

    def test_run_table_respects_top_and_escapes(self):
        self._write([json.dumps({"goal": "alpha|one", "status": "done", "pointers": "p1"}),
                     json.dumps({"goal": "alpha two", "pointers": ["p2", "p3"]})])
        rc, summary, lines = self._run("alpha", top=1)
        self.assertEqual(summary["hits"], 1)
        self.assertEqual(lines[0], "| goal | status (provenance) | last-touched | pointers |")
        self.assertIn(lines[2], {"| alpha\\|one | done |  | p1 |", "| alpha two | UNKNOWN |  | p2; p3 |"})

    def test_run_negative_top_gives_no_hits(self):
        self._write([json.dumps({"goal": "alpha"})])
        _, summary, lines = self._run("alpha", top=-3)
        self.assertEqual(summary["hits"], 0)
        self.assertEqual(lines[0], "NO-MATCH")


if __name__ == "__main__":
    unittest.main()
