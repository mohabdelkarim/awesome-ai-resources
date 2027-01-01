"""Offline tests for the link checker. Run: python -m unittest discover -s scripts -p "test_*.py"."""

import re
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_and_repair_links as repair  # noqa: E402
import verify_links  # noqa: E402
from check_and_repair_links import build_telegram_message, replace_url, write_report  # noqa: E402
from verify_links import (  # noqa: E402
    CheckResult,
    LinkRef,
    check_url,
    extract_links,
    moved_warning,
    recheck_unconfirmed,
    repo_root,
)


def result(old: str, new: str) -> CheckResult:
    return CheckResult(LinkRef("x", old, 1), True, 200, None, new)


def answered(status: int | None) -> CheckResult:
    """A result as check_url would build it for this HTTP status."""
    ok = status in {200, 401, 403, 429}
    return CheckResult(LinkRef("Foo", "https://a.com", 3), ok, status, None)


class StatusTest(unittest.TestCase):
    def check(self, status: int) -> CheckResult:
        error = urllib.error.HTTPError("https://a.com", status, "x", None, None)
        with mock.patch.object(verify_links.urllib.request, "urlopen", side_effect=error):
            return check_url(LinkRef("Foo", "https://a.com", 3))

    def test_blocked_requests_are_neither_confirmed_nor_dead(self):
        for status in (401, 403, 429):
            result = self.check(status)
            self.assertTrue(result.ok, status)
            self.assertFalse(result.confirmed, status)

    def test_missing_and_failing_pages_are_dead(self):
        for status in (404, 410, 503):
            result = self.check(status)
            self.assertFalse(result.ok, status)
            self.assertFalse(result.confirmed, status)


class HiddenFailureTest(unittest.TestCase):
    """Discord and YouTube answer 200 even when the invite or video is gone."""

    def check(self, url: str, final_url: str, lookup) -> CheckResult:
        page = mock.MagicMock()
        page.__enter__.return_value = mock.Mock(status=200, geturl=lambda: final_url)
        if isinstance(lookup, int) and lookup != 200:
            lookup = urllib.error.HTTPError("https://api", lookup, "x", None, None)
        elif lookup == 200:
            lookup = page
        with mock.patch.object(verify_links.urllib.request, "urlopen", side_effect=[page, lookup]):
            return check_url(LinkRef("Foo", url, 3))

    def test_missing_invite_or_playlist_is_dead(self):
        for url, final_url in [
            ("https://discord.com/invite/gone", "https://discord.com/invite/gone"),
            ("https://huggingface.co/join/discord", "https://discord.com/invite/gone"),
            ("https://www.youtube.com/playlist?list=x", "https://consent.youtube.com/m?c=1"),
        ]:
            result = self.check(url, final_url, 404)
            self.assertFalse(result.ok, url)
            self.assertEqual(result.status, 404)

    def test_working_invite_or_failed_lookup_keeps_the_page_result(self):
        for lookup in (200, 429, 500, TimeoutError("slow")):
            result = self.check("https://discord.gg/x", "https://discord.com/invite/x", lookup)
            self.assertTrue(result.confirmed, lookup)


class ExtractLinksTest(unittest.TestCase):
    def test_a_url_used_twice_is_checked_once(self):
        text = "1. [A](https://a.com/)\n* [A](https://a.com/): Foo. https://b.com/"
        self.assertEqual(
            [(ref.url, ref.line) for ref in extract_links(text)],
            [("https://a.com/", 1), ("https://b.com/", 2)],
        )


class RecheckTest(unittest.TestCase):
    def test_only_unconfirmed_links_are_checked_again(self):
        good, flaky = answered(200), answered(503)
        recovered = answered(200)
        with mock.patch.object(verify_links, "check_url", return_value=recovered) as check:
            results = recheck_unconfirmed([good, flaky], delay=0)
        check.assert_called_once_with(flaky.ref)
        self.assertIs(results[0], good)
        self.assertIs(results[1], recovered)

    def test_no_wait_when_everything_is_confirmed(self):
        with mock.patch.object(verify_links.time, "sleep") as sleep:
            recheck_unconfirmed([answered(200)], delay=60)
        sleep.assert_not_called()


class RepairFlowTest(unittest.TestCase):
    """Run the whole weekly check offline against a temporary repository."""

    def run_main(
        self, first: int, second: int, suggestion_status: int = 200,
        suggestion: str = "https://b.org/",
    ):
        old = "https://a.com/x"
        answers = iter([first, second, suggestion_status])

        def fake_check(ref, timeout=20.0):
            result = answered(next(answers))
            result.ref = ref
            return result

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            source = root / "data" / "resources.yml"
            source.write_text(f"url: {old}\n", encoding="utf-8")
            (root / "data" / "readme-template.md").write_text("Foo\n", encoding="utf-8")
            (root / "README.md").write_text(f"* [Foo]({old}): Bar.\n", encoding="utf-8")
            with (
                mock.patch.object(repair, "repo_root", return_value=root),
                mock.patch.object(repair, "load_dotenv"),
                mock.patch.object(repair, "send_telegram_message"),
                mock.patch.object(repair, "review_warning", return_value=None),
                mock.patch.object(repair, "rebuild_readme", return_value=0) as rebuild,
                mock.patch.object(repair, "check_url", side_effect=fake_check),
                mock.patch.object(verify_links, "check_url", side_effect=fake_check),
                mock.patch.object(verify_links.time, "sleep"),
                mock.patch.dict(repair.os.environ, {"GROQ_API_KEY": "test"}),
                mock.patch.object(
                    repair, "groq_suggest_replacement", return_value=suggestion
                ) as suggest,
            ):
                repair.main()
            text = source.read_text(encoding="utf-8")
            # The README is rebuilt only when its source changed.
            self.assertEqual(rebuild.called, old not in text)
            return suggest, text

    def test_one_failure_does_not_ask_for_a_replacement(self):
        suggest, data = self.run_main(503, 200)
        suggest.assert_not_called()
        self.assertIn("https://a.com/x", data)

    def test_two_failures_suggest_a_replacement(self):
        _, data = self.run_main(404, 404)
        self.assertIn("https://b.org/", data)

    def test_blocked_suggestion_is_not_used(self):
        _, data = self.run_main(404, 404, suggestion_status=403)
        self.assertIn("https://a.com/x", data)

    def test_suggestion_that_would_break_the_data_is_not_used(self):
        for suggestion in ("http://b.org/", "https://a.com/x/"):
            _, data = self.run_main(404, 404, suggestion=suggestion)
            self.assertEqual(data, "url: https://a.com/x\n")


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
    def test_join_link_that_leads_to_discord_by_design(self):
        ref = LinkRef("Foo", "https://huggingface.co/join/discord", 3)
        final = "https://discord.com/invite/abc"
        self.assertIsNone(moved_warning(CheckResult(ref, True, 200, None, final)))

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

    def test_unconfirmed_links_are_listed_and_prevent_healthy_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "r.md"
            write_report(path, [], 2, 1, [], [answered(403)])
            text = path.read_text(encoding="utf-8")
        self.assertIn("* Not confirmed: **1**", text)
        self.assertIn("`https://a.com` (HTTP 403)", text)
        self.assertNotIn("All links healthy", text)

    def test_telegram_message_reports_unconfirmed_links(self):
        text = build_telegram_message(
            checked=2, confirmed=1, repairs=[], warnings=[],
            unconfirmed=[answered(403)], repo_url="https://example.com",
        )
        self.assertIn("Not confirmed: 1", text)
        self.assertNotIn("all links healthy", text)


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
            r"`(Beginner|Intermediate|Advanced)` "
            r"`(Free|Open source|Free tier|Partly free|Preview only)`( `Editor's pick`)?"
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
