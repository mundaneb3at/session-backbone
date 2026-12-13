"""Unit tests for prompt-cluster.py: normalize, extract_file, jaccard, cluster, signature, score (DIR376J, 2026-12-12)."""
import importlib.util
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("prompt_cluster_under_test", ROOT / "prompt-cluster.py")
pc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pc)


class Normalize(unittest.TestCase):
    def test_strips_paths_urls_digits_and_punctuation(self):
        text = r"Open C:\Users\you\file.md and https://a.b/c then ./rel/path 42 times!"
        self.assertEqual(pc.normalize(text), "open and then times")

    def test_none_and_empty(self):
        self.assertEqual(pc.normalize(None), "")
        self.assertEqual(pc.normalize("123 !!"), "")


class ExtractFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_blockquotes_numbered_prompts_and_grill_skip(self):
        path = self.dir / "fallback-stem.md"
        path.write_text("\n".join([
            "session_id: abc-123", "> quoted line one", "> quoted line two", "",
            "## Prompts", "1. first prompt", "continues here", "2. second prompt",
            "## Grill prompts", "1. skipped grill item", "## Other", "3. third"]) + "\n", encoding="utf-8")
        stats = Counter()
        prompts = pc.extract_file(path, stats)
        self.assertEqual([p["text"] for p in prompts],
                         ["quoted line one\nquoted line two", "first prompt continues here", "second prompt", "third"])
        self.assertEqual({p["session_id"] for p in prompts}, {"abc-123"})
        self.assertEqual(stats["read_errors"], 0)

    def test_session_id_defaults_to_file_stem(self):
        path = self.dir / "my-session.md"
        path.write_text("## Prompts\n1. hello\n", encoding="utf-8")
        self.assertEqual(pc.extract_file(path, Counter())[0]["session_id"], "my-session")

    def test_missing_file_counts_read_error(self):
        stats = Counter()
        self.assertEqual(pc.extract_file(self.dir / "absent.md", stats), [])
        self.assertEqual(stats["read_errors"], 1)


class Clustering(unittest.TestCase):
    def test_jaccard(self):
        self.assertEqual(pc.jaccard(set(), set()), 1.0)
        self.assertAlmostEqual(pc.jaccard({"a", "b"}, {"b", "c"}), 1 / 3)
        self.assertEqual(pc.jaccard({"a"}, set()), 0.0)

    def test_cluster_groups_at_055_threshold(self):
        prompts = [{"text": "fix the build script now"}, {"text": "fix the build script today"},
                   {"text": "write essay draft"}]
        groups = pc.cluster(prompts)
        self.assertEqual([[p["text"] for p in g] for g in groups],
                         [["fix the build script now", "fix the build script today"], ["write essay draft"]])

    def test_signature_majority_tokens(self):
        group = [{"tokens": {"a", "b"}, "normalized": "a b"}, {"tokens": {"a", "c"}, "normalized": "a c"},
                 {"tokens": {"a", "d"}, "normalized": "a d"}]
        self.assertEqual(pc.signature(group), "a")

    def test_signature_falls_back_to_shortest_normalized(self):
        group = [{"tokens": {"x"}, "normalized": "xxx"}, {"tokens": {"y"}, "normalized": "yy"},
                 {"tokens": {"z"}, "normalized": "zz"}]
        self.assertEqual(pc.signature(group), "yy")

    def test_score_is_size_times_mean_tokens(self):
        self.assertEqual(pc.score([{"tokens": {"a", "b"}}, {"tokens": {"a", "b", "c", "d"}}]), 6.0)
        self.assertEqual(pc.score([]), 0.0)


if __name__ == "__main__":
    unittest.main()
