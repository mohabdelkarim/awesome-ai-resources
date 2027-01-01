#!/usr/bin/env python3
"""Extract and verify HTTP(S) links from README.md."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

MARKDOWN_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BARE_URL_RE = re.compile(r"(?<!\()(?<!\]\()https?://[^\s<>\")\]]+")
USER_AGENT = (
    "Mozilla/5.0 (compatible; AwesomeAIResourcesLinkCheck/1.0; "
    "+https://github.com/mohabdelkarim/awesome-ai-resources)"
)

# The server answered but refused the script. The link is not dead, yet the page
# was never seen, so these are reported as "not confirmed" instead of healthy.
SOFT_OK_STATUSES = {401, 403, 429}

GITHUB_REPO_RE = re.compile(r"https://github\.com/((?!features/)[^/\s#?]+/[^/\s#?]+)/?$")
# Short links that redirect to another domain by design.
EXPECTED_REDIRECT_HOSTS = {"awesome.re", "discord.gg"}
EXPECTED_REDIRECT_URLS = {"https://huggingface.co/join/discord"}

DISCORD_INVITE_RE = re.compile(r"https://(?:discord\.gg|(?:www\.)?discord\.com/invite)/([\w-]+)")
YOUTUBE_RE = re.compile(r"https://www\.youtube\.com/(?:playlist|watch)\?")


def ssl_context() -> ssl.SSLContext:
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:  # noqa: BLE001
        return ssl.create_default_context()


@dataclass(frozen=True)
class LinkRef:
    text: str
    url: str
    line: int


@dataclass
class CheckResult:
    ref: LinkRef
    ok: bool
    status: int | None
    error: str | None
    final_url: str | None = None

    @property
    def confirmed(self) -> bool:
        """True only if the page itself was served."""
        return self.ok and self.status not in SOFT_OK_STATUSES

    @property
    def detail(self) -> str:
        return f"HTTP {self.status}" if self.status else self.error or "no answer"


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def extract_links(markdown: str) -> list[LinkRef]:
    refs: list[LinkRef] = []
    seen: set[str] = set()
    for line_no, line in enumerate(markdown.splitlines(), start=1):
        for match in MARKDOWN_LINK_RE.finditer(line):
            if match.group(2) in seen:
                continue
            seen.add(match.group(2))
            refs.append(LinkRef(text=match.group(1), url=match.group(2), line=line_no))
        # Table cells and bare URLs
        stripped = MARKDOWN_LINK_RE.sub(" ", line)
        for match in BARE_URL_RE.finditer(stripped):
            url = match.group(0).rstrip(".,;")
            if url in seen:
                continue
            seen.add(url)
            refs.append(LinkRef(text=url, url=url, line=line_no))
    return refs


def lookup_url(url: str) -> str | None:
    """Address that tells whether a Discord invite or YouTube link still exists."""
    if match := DISCORD_INVITE_RE.match(url):
        return f"https://discord.com/api/v10/invites/{match.group(1)}"
    if YOUTUBE_RE.match(url):
        query = urllib.parse.urlencode({"url": url, "format": "json"})
        return f"https://www.youtube.com/oembed?{query}"
    return None


def hidden_failure(ref: LinkRef, final_url: str, timeout: float) -> int | None:
    """These sites serve a 200 page for missing content. Return the real status."""
    lookup = lookup_url(final_url) or lookup_url(ref.url)
    if not lookup:
        return None
    request = urllib.request.Request(lookup, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl_context()):
            return None
    except urllib.error.HTTPError as exc:
        return exc.code if exc.code in {400, 404} else None
    except Exception:  # noqa: BLE001 - a failed lookup proves nothing about the link
        return None


def check_url(ref: LinkRef, timeout: float = 20.0) -> CheckResult:
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    context = ssl_context()
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(ref.url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
                status = getattr(response, "status", None) or response.getcode()
                if 200 <= int(status) < 400:
                    if missing := hidden_failure(ref, response.geturl(), timeout):
                        error = f"The page opens, but its content is gone (HTTP {missing})"
                        return CheckResult(ref=ref, ok=False, status=missing, error=error)
                    return CheckResult(
                        ref=ref,
                        ok=True,
                        status=int(status),
                        error=None,
                        final_url=response.geturl(),
                    )
                # Some hosts reject HEAD; retry with GET
                if method == "HEAD" and int(status) in {403, 405, 501}:
                    continue
                return CheckResult(
                    ref=ref,
                    ok=False,
                    status=int(status),
                    error=f"HTTP {status}",
                )
        except urllib.error.HTTPError as exc:
            # Treat common anti-bot / method issues as soft pass on GET body
            if method == "HEAD" and exc.code in {403, 405, 501}:
                continue
            if exc.code in SOFT_OK_STATUSES:
                # Reachable but gated / rate-limited: not dead, not confirmed
                return CheckResult(ref=ref, ok=True, status=exc.code, error=None)
            if method == "HEAD":
                continue
            return CheckResult(ref=ref, ok=False, status=exc.code, error=str(exc))
        except Exception as exc:  # noqa: BLE001 - collect any network failure
            if method == "HEAD":
                continue
            return CheckResult(ref=ref, ok=False, status=None, error=str(exc))
    return CheckResult(ref=ref, ok=False, status=None, error="unreachable")


def recheck_unconfirmed(results: list[CheckResult], delay: float = 60.0) -> list[CheckResult]:
    """Check failed and blocked links once more, so a brief outage is not a dead link."""
    if all(result.confirmed for result in results):
        return results
    time.sleep(delay)
    return [result if result.confirmed else check_url(result.ref) for result in results]


def _site(url: str) -> str:
    """Last two host labels: enough to tell a moved site from a www/docs hop."""
    host = urllib.parse.urlsplit(url).hostname or ""
    return ".".join(host.split(".")[-2:])


def moved_warning(result: CheckResult) -> str | None:
    """A 200 after a redirect to another site often means the resource is gone."""
    old, new = result.ref.url, result.final_url
    if not result.ok or not new:
        return None
    host = urllib.parse.urlsplit(old).hostname
    if old in EXPECTED_REDIRECT_URLS or host in EXPECTED_REDIRECT_HOSTS:
        return None
    old_repo, new_repo = GITHUB_REPO_RE.match(old), GITHUB_REPO_RE.match(new)
    if old_repo and new_repo and old_repo.group(1).lower() != new_repo.group(1).lower():
        return f"repository moved to {new}"
    if _site(old) != _site(new):
        return f"redirects to another site: {new}"
    return None


def archived_warning(url: str) -> str | None:
    """Report archived GitHub repositories; lookup errors are not warnings."""
    match = GITHUB_REPO_RE.match(url)
    if not match:
        return None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        f"https://api.github.com/repos/{match.group(1)}", headers=headers
    )
    try:
        with urllib.request.urlopen(request, timeout=20, context=ssl_context()) as response:
            archived = json.loads(response.read().decode("utf-8")).get("archived")
    except Exception as exc:  # noqa: BLE001
        print(f"Archive lookup failed for {url}: {exc}", file=sys.stderr)
        return None
    return "GitHub repository is archived" if archived else None


def review_warning(result: CheckResult) -> str | None:
    return moved_warning(result) or (archived_warning(result.ref.url) if result.ok else None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--readme",
        type=Path,
        default=repo_root() / "README.md",
        help="Path to README.md",
    )
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument(
        "--fail-on-dead",
        action="store_true",
        help="Exit non-zero if any link is dead",
    )
    args = parser.parse_args()

    markdown = args.readme.read_text(encoding="utf-8")
    refs = extract_links(markdown)
    print(f"Checking {len(refs)} links in {args.readme} ...")

    results: list[CheckResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(check_url, ref) for ref in refs]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda r: (r.ref.line, r.ref.url))
    dead = [r for r in results if not r.ok]
    confirmed = [r for r in results if r.confirmed]
    unconfirmed = len(results) - len(confirmed) - len(dead)

    for result in results:
        mark = "OK " if result.confirmed else "????" if result.ok else "DEAD"
        detail = result.status if result.status is not None else result.error
        print(f"[{mark}] L{result.ref.line}: {result.ref.url} ({detail})")

    print(
        f"\nConfirmed: {len(confirmed)} | Not confirmed: {unconfirmed} | "
        f"Dead: {len(dead)} | Total: {len(results)}"
    )
    if dead:
        print("\nDead links:")
        for result in dead:
            print(f"- L{result.ref.line} {result.ref.url} :: {result.error or result.status}")

    if args.fail_on_dead and dead:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
