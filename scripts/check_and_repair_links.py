#!/usr/bin/env python3
"""Weekly link check: verify README URLs, suggest replacements via Groq, notify Telegram.

Replacements are written to the files in data/, and README.md is rebuilt from them. The
workflow publishes them on a separate branch for review; they never go straight to main.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path

# Reuse verification helpers
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_readme import run as rebuild_readme  # noqa: E402
from verify_links import (  # noqa: E402
    CheckResult,
    LinkRef,
    check_url,
    extract_links,
    recheck_unconfirmed,
    repo_root,
    review_warning,
)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
URL_IN_TEXT_RE = re.compile(r"https?://[^\s\"'<>)\]]+")


@dataclass
class Repair:
    old_url: str
    new_url: str | None
    title: str
    line: int
    reason: str
    status: str  # suggested | unresolved


def load_dotenv(path: Path) -> None:
    """Minimal .env loader (no extra dependency required)."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value


def section_for_line(markdown: str, line_no: int) -> str:
    lines = markdown.splitlines()
    current = "General"
    for idx, line in enumerate(lines, start=1):
        if idx > line_no:
            break
        if line.startswith("#"):
            current = line.lstrip("#").strip()
    return current


def groq_suggest_replacement(
    *,
    title: str,
    url: str,
    section: str,
    error: str,
    api_key: str,
) -> str | None:
    system = (
        "You repair broken links in an Awesome AI Resources README. "
        "Suggest ONE legal, free-or-freemium replacement URL with the same purpose. "
        "Prefer official docs, GitHub repos, arXiv, Hugging Face, course homepages. "
        "Never suggest mega.nz, pirate mirrors, or paywalled ebook dumps. "
        'Respond with JSON only: {"url": "https://...", "reason": "..."}. '
        'If you cannot find a good replacement, return {"url": null, "reason": "..."}.'
    )
    user = (
        f"Broken link title: {title}\n"
        f"Section: {section}\n"
        f"Old URL: {url}\n"
        f"Error: {error}\n"
        "Return JSON only."
    )
    payload = {
        "model": GROQ_MODEL,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    request = urllib.request.Request(
        GROQ_URL,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (compatible; AwesomeAIResourcesLinkRepair/1.0; "
                "+https://github.com/mohabdelkarim/awesome-ai-resources)"
            ),
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"Groq request failed for {url}: {exc}", file=sys.stderr)
        return None

    try:
        content = body["choices"][0]["message"]["content"]
        parsed = json.loads(content)
    except (KeyError, IndexError, json.JSONDecodeError) as exc:
        print(f"Groq parse failed for {url}: {exc}", file=sys.stderr)
        raw = body.get("choices", [{}])[0].get("message", {}).get("content", "")
        match = URL_IN_TEXT_RE.search(raw or "")
        return match.group(0) if match else None

    suggested = parsed.get("url")
    if not suggested or not isinstance(suggested, str):
        return None
    suggested = suggested.strip()
    if not suggested.startswith(("http://", "https://")):
        return None
    if suggested.rstrip("/") == url.rstrip("/"):
        return None
    return suggested


def replace_url(markdown: str, old_url: str, new_url: str) -> str:
    """Replace whole URLs only, so a site root never rewrites its deeper links."""
    pattern = re.escape(old_url) + r"(?=[\s)\]>\"'|]|[.,;]?(?:\s|$))"
    return re.sub(pattern, lambda _: new_url, markdown)


def write_report(
    path: Path,
    repairs: list[Repair],
    checked: int,
    confirmed: int,
    warnings: list[tuple[LinkRef, str]],
    unconfirmed: list[CheckResult] | None = None,
) -> None:
    unconfirmed = unconfirmed or []
    lines = [
        f"# Link report: {date.today().isoformat()}",
        "",
        f"* Checked: **{checked}**",
        f"* Confirmed: **{confirmed}**",
        f"* Not confirmed: **{len(unconfirmed)}**",
        f"* Dead found: **{len(repairs)}**",
        f"* Suggested: **{sum(1 for r in repairs if r.status == 'suggested')}**",
        f"* Unresolved: **{sum(1 for r in repairs if r.status == 'unresolved')}**",
        f"* Needs review: **{len(warnings)}**",
        "",
    ]
    if not repairs and not warnings and not unconfirmed:
        lines.append("All links healthy. No action needed.")
    if unconfirmed:
        lines.extend([
            "## Not confirmed",
            "",
            "These sites answered but blocked the script. Open them in a browser to check.",
            "",
        ])
        lines.extend(
            f"* L{r.ref.line} {r.ref.text}: `{r.ref.url}` ({r.detail})" for r in unconfirmed
        )
        lines.append("")
    if warnings:
        lines.extend(["## Needs review", ""])
        lines.extend(f"* L{ref.line} {ref.text}: `{ref.url}` ({why})" for ref, why in warnings)
        lines.append("")
    if repairs:
        lines.append("## Details")
        lines.append("")
        for repair in repairs:
            lines.append(f"### L{repair.line}: {repair.title}")
            lines.append(f"* Old: `{repair.old_url}`")
            if repair.new_url:
                lines.append(f"* New: `{repair.new_url}`")
            lines.append(f"* Status: `{repair.status}`")
            lines.append(f"* Notes: {repair.reason}")
            lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def build_telegram_message(
    *,
    checked: int,
    confirmed: int,
    repairs: list[Repair],
    warnings: list[tuple[LinkRef, str]],
    unconfirmed: list[CheckResult],
    repo_url: str,
) -> str:
    suggested = [r for r in repairs if r.status == "suggested"]
    unresolved = [r for r in repairs if r.status == "unresolved"]
    lines = [
        "Awesome AI Resources - Link Check",
        f"Date: {date.today().isoformat()}",
        f"Checked: {checked}",
        f"Confirmed: {confirmed}",
        f"Not confirmed: {len(unconfirmed)}",
        f"Dead: {len(repairs)}",
        f"Suggested: {len(suggested)}",
        f"Unresolved: {len(unresolved)}",
        f"Needs review: {len(warnings)}",
        "",
    ]
    if not repairs and not warnings and not unconfirmed:
        lines.append("Status: all links healthy.")
    if unconfirmed:
        lines.append("Not confirmed (open in a browser):")
        lines.extend(f"- {r.ref.text}: {r.detail}" for r in unconfirmed[:10])
    if warnings:
        lines.append("Needs review:")
        lines.extend(f"- {ref.text}: {why}" for ref, why in warnings[:10])
    if repairs:
        if suggested:
            lines.append("Suggested:")
            for item in suggested[:10]:
                lines.append(f"- {item.title}")
                lines.append(f"  {item.old_url} -> {item.new_url}")
        if unresolved:
            lines.append("Unresolved:")
            for item in unresolved[:10]:
                lines.append(f"- {item.title}: {item.old_url}")
    lines.extend(["", f"Repo: {repo_url}"])
    return "\n".join(lines)


def send_telegram_message(text: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Telegram skipped: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set.")
        return False

    endpoint = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode(
        {
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": "true",
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.loads(response.read().decode("utf-8"))
        if not body.get("ok"):
            print(f"Telegram API error: {body}", file=sys.stderr)
            return False
        print("Telegram notification sent.")
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"Telegram send failed: {exc}", file=sys.stderr)
        return False


def main() -> int:
    root = repo_root()
    load_dotenv(root / ".env")

    readme_path = root / "README.md"
    report_path = root / "link-health-report.md"
    markdown = readme_path.read_text(encoding="utf-8")
    refs = extract_links(markdown)
    repo_url = os.environ.get(
        "REPO_URL",
        "https://github.com/mohabdelkarim/awesome-ai-resources",
    )

    print(f"Checking {len(refs)} links...")
    results: list[CheckResult] = []
    for ref in refs:
        results.append(check_url(ref))
    results = recheck_unconfirmed(results)
    for result in results:
        mark = "OK" if result.confirmed else "NOT CONFIRMED" if result.ok else "DEAD"
        print(f"[{mark}] L{result.ref.line}: {result.ref.url}")

    warnings: list[tuple[LinkRef, str]] = []
    for result in results:
        why = review_warning(result)
        if why:
            warnings.append((result.ref, why))
            print(f"[REVIEW] L{result.ref.line}: {result.ref.url} ({why})")

    dead = [r for r in results if not r.ok]
    unconfirmed = [r for r in results if r.ok and not r.confirmed]
    confirmed_count = sum(1 for r in results if r.confirmed)
    repairs: list[Repair] = []
    exit_code = 0

    if not dead:
        write_report(
            report_path, repairs, len(results), confirmed_count, warnings, unconfirmed
        )
        print("No dead links.")
    else:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key:
            print("GROQ_API_KEY missing; writing unresolved report only.", file=sys.stderr)
            for result in dead:
                repairs.append(
                    Repair(
                        old_url=result.ref.url,
                        new_url=None,
                        title=result.ref.text,
                        line=result.ref.line,
                        reason=result.error or f"HTTP {result.status}",
                        status="unresolved",
                    )
                )
            write_report(
                report_path, repairs, len(results), confirmed_count, warnings, unconfirmed
            )
            exit_code = 1
        else:
            sources = [root / "data" / "resources.yml", root / "data" / "readme-template.md"]
            original = {path: path.read_text(encoding="utf-8") for path in sources}
            updated = dict(original)
            for result in dead:
                section = section_for_line(markdown, result.ref.line)
                err = result.error or f"HTTP {result.status}"
                suggestion = groq_suggest_replacement(
                    title=result.ref.text,
                    url=result.ref.url,
                    section=section,
                    error=err,
                    api_key=api_key,
                )
                if not suggestion:
                    repairs.append(
                        Repair(
                            old_url=result.ref.url,
                            new_url=None,
                            title=result.ref.text,
                            line=result.ref.line,
                            reason=f"No Groq suggestion ({err})",
                            status="unresolved",
                        )
                    )
                    continue

                known = {ref.url.rstrip("/") for ref in refs}
                if not suggestion.startswith("https://") or suggestion.rstrip("/") in known:
                    repairs.append(
                        Repair(
                            old_url=result.ref.url,
                            new_url=suggestion,
                            title=result.ref.text,
                            line=result.ref.line,
                            reason="Suggested URL is already in the list or not https",
                            status="unresolved",
                        )
                    )
                    continue

                probe = check_url(
                    LinkRef(text=result.ref.text, url=suggestion, line=result.ref.line)
                )
                if not probe.confirmed:
                    repairs.append(
                        Repair(
                            old_url=result.ref.url,
                            new_url=suggestion,
                            title=result.ref.text,
                            line=result.ref.line,
                            reason=f"Suggested URL could not be confirmed ({probe.detail})",
                            status="unresolved",
                        )
                    )
                    continue

                updated = {
                    path: replace_url(text, result.ref.url, suggestion)
                    for path, text in updated.items()
                }
                repairs.append(
                    Repair(
                        old_url=result.ref.url,
                        new_url=suggestion,
                        title=result.ref.text,
                        line=result.ref.line,
                        reason=f"Suggested after original failure: {err}",
                        status="suggested",
                    )
                )
                print(f"Suggested: {result.ref.url} -> {suggestion}")

            if updated != original:
                for path, text in updated.items():
                    path.write_text(text, encoding="utf-8", newline="\n")
                if rebuild_readme():
                    raise RuntimeError("README.md could not be rebuilt from the suggested links")

            write_report(
                report_path, repairs, len(results), confirmed_count, warnings, unconfirmed
            )
            print(f"Wrote {report_path.name}")

    message = build_telegram_message(
        checked=len(results),
        confirmed=confirmed_count,
        repairs=repairs,
        warnings=warnings,
        unconfirmed=unconfirmed,
        repo_url=repo_url,
    )
    send_telegram_message(message)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
