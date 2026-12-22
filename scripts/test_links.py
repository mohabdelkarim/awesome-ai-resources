"""Offline tests for the link checker. Run: python -m unittest discover -s scripts -p "test_*.py"."""

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_and_repair_links import replace_url, write_report  # noqa: E402
from verify_links import CheckResult, LinkRef, moved_warning, repo_root  # noqa: E402


def result(old: str, new: str) -> CheckResult:
    return CheckResult(LinkRef("x", old, 1), True, 200, None, new)


class ReplaceUrlTest(unittest.TestCase):
    def test_site_root_does_not_touch_deeper_links(self):
        text = "[A](https://a.com/) [B](https://a.com/docs) | https://a.com/ |"
        self.assertEqual(
            replace_url(text, "https://a.com/", "https://b.org/"),
            "[A](https://b.org/) [B](https://a.com/docs) | https://b.org/ |",
        )

    def test_longer_slug_is_untouched(self):
        text = "[A](https://a.com/x) [B](https://a.com/x-2)"
        self.assertEqual(
            replace_url(text, "https://a.com/x", "https://b.org/"),
            "[A](https://b.org/) [B](https://a.com/x-2)",
        )


class MovedWarningTest(unittest.TestCase):
    def test_flags_other_site_and_renamed_repo(self):
        self.assertIn("another site", moved_warning(
            result("https://paperswithcode.com/", "https://huggingface.co/papers/trending")))
        self.assertIn("moved", moved_warning(
            result("https://github.com/ggerganov/llama.cpp", "https://github.com/ggml-org/llama.cpp")))

    def test_ignores_harmless_redirects(self):
        for old, new in [
            ("https://www.eleuther.ai/", "https://eleuther.ai/"),
            ("https://pytorch.org/tutorials/", "https://docs.pytorch.org/tutorials/"),
            ("https://discord.gg/langchain", "https://discord.com/invite/langchain"),
        ]:
            self.assertIsNone(moved_warning(result(old, new)), old)


class ReportTest(unittest.TestCase):
    def test_warnings_prevent_healthy_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "r.md"
            write_report(path, [], 1, 1, [(LinkRef("Foo", "https://a.com", 3), "archived")])
            text = path.read_text(encoding="utf-8")
        self.assertIn("## Needs review", text)
        self.assertNotIn("All links healthy", text)


class ReadmeFormatTest(unittest.TestCase):
    def setUp(self):
        self.text = (repo_root() / "README.md").read_text(encoding="utf-8")
        self.entries = [
            line for line in self.text.splitlines()
            if line.startswith("* [") and "](http" in line
        ]

    def test_entries_follow_the_contributing_format(self):
        pattern = re.compile(
            r"\* \[[^\]]+\]\(https://[^)\s]+\): .+\. "
            r"`(Beginner|Intermediate|Advanced)`( `Editor's pick`)?"
        )
        bad = [line for line in self.entries if not pattern.fullmatch(line)]
        self.assertEqual(bad, [])

    def test_no_duplicate_urls(self):
        urls = [re.search(r"\]\((\S+?)/?\)", line).group(1) for line in self.entries]
        self.assertEqual(sorted({u for u in urls if urls.count(u) > 1}), [])

    def test_contents_links_point_to_headings(self):
        headings = {
            re.sub(r"[^\w\- ]", "", line.lstrip("# ").lower()).replace(" ", "-")
            for line in self.text.splitlines() if re.match(r"#+ ", line)
        }
        anchors = re.findall(r"\]\(#([^)]+)\)", self.text)
        self.assertTrue(anchors)
        self.assertEqual([a for a in anchors if a not in headings], [])


if __name__ == "__main__":
    unittest.main()
