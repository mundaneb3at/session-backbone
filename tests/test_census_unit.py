"""Unit tests for census.py: norm, rel, top, load_rules, classify, parse_robo (DIR376J, 2026-12-12)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("census_under_test", ROOT / "census.py")
census = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(census)


class PathHelpers(unittest.TestCase):
    def test_norm(self):
        self.assertEqual(census.norm(".\\a\\b/"), "a/b")
        self.assertEqual(census.norm("././x"), "x")
        self.assertEqual(census.norm(""), ".")
        self.assertEqual(census.norm(None), ".")

    def test_rel_and_top(self):
        root = Path(tempfile.gettempdir())
        self.assertEqual(census.rel(root / "a" / "b", root), "a/b")
        self.assertEqual(census.rel(root, root), ".")
        self.assertEqual(census.top("."), ".")
        self.assertEqual(census.top("a/b/c"), "a")


class LoadRules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "dispositions.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_rows_kept_and_bad_rows_warned_with_line_numbers(self):
        self.path.write_text("﻿pattern,disposition,reason\n"
                             "./docs/,keep-in-place,\n"       # line 2: valid, normalized
                             ",archive,dest=x\n"              # line 3: missing pattern
                             "tmp,shred,\n"                   # line 4: invalid disposition
                             "old,move,no destination\n"      # line 5: move without dest=
                             "old2,archive,dest=_archive/\n",  # line 6: valid
                             encoding="utf-8")
        warnings = []
        rules = census.load_rules(self.path, warnings)
        self.assertEqual(rules, [("docs", "keep-in-place", "", 2), ("old2", "archive", "dest=_archive/", 6)])
        self.assertEqual([(w[2], w[3]) for w in warnings],
                         [("missing-pattern", 3), ("invalid-disposition", 4), ("missing-dest-in-reason", 5)])

    def test_missing_file_is_a_warning_not_a_crash(self):
        warnings = []
        self.assertEqual(census.load_rules(Path(self.tmp.name) / "absent.csv", warnings), [])
        self.assertTrue(warnings[0][2].startswith("read-error: "))

    def test_no_path_means_no_rules(self):
        warnings = []
        self.assertEqual(census.load_rules("", warnings), [])
        self.assertEqual(warnings, [])


class Classify(unittest.TestCase):
    RULES = [("a", "archive", "dest=x", 2), ("a/b", "keep-in-place", "", 3), ("a/b/c.txt", "gated", "", 4)]

    def test_exact_then_longest_prefix(self):
        self.assertEqual(census.classify("a/b/c.txt", True, self.RULES), ("gated", ""))
        self.assertEqual(census.classify("a/b/d", True, self.RULES), ("keep-in-place", ""))
        self.assertEqual(census.classify("./a/z", True, self.RULES), ("archive", "dest=x"))

    def test_prefix_needs_a_path_separator(self):
        self.assertEqual(census.classify("ab", True, self.RULES), ("", ""))

    def test_dot_rule_matches_only_root(self):
        rules = [(".", "keep-in-place", "", 2)]
        self.assertEqual(census.classify(".", False, rules), ("keep-in-place", ""))
        self.assertEqual(census.classify("x", True, rules), ("", ""))

    def test_later_duplicate_rule_wins(self):
        rules = [("x", "gated", "", 2), ("x", "move", "dest=y", 3)]
        self.assertEqual(census.classify("x", True, rules), ("move", "dest=y"))


class ParseRobo(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(census.parse_robo("  Dirs :  3\n   Files :     1,234     0\n"), 1234)
        self.assertEqual(census.parse_robo("Files: 1.234.567"), 1234567)
        self.assertEqual(census.parse_robo("files : 12"), 12)

    def test_no_match(self):
        self.assertIsNone(census.parse_robo("Dirs : 3"))
        self.assertIsNone(census.parse_robo(None))


if __name__ == "__main__":
    unittest.main()
