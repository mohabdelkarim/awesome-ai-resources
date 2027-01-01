#!/usr/bin/env python3
"""Build README.md from data/resources.yml and data/readme-template.md.

Run without options to write README.md, or with --check to only compare.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "resources.yml"
TEMPLATE_PATH = ROOT / "data" / "readme-template.md"
README_PATH = ROOT / "README.md"

LEVELS = {"beginner": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced"}
ACCESS = {
    "free": "Free",
    "open-source": "Open source",
    "free-tier": "Free tier",
    "partly-free": "Partly free",
    "preview": "Preview only",
}
REQUIRES = {"programming", "python", "math", "ml", "deep-learning", "llm"}
REQUIRED_FIELDS = ("id", "name", "url", "description", "level", "access", "requires")
PATH_FIELDS = ("id", "title", "name", "goal", "needs", "text", "steps")
STEP_FIELDS = ("title", "stop", "text", "resources")
# A free tier can shrink or ask for a card, so the zero cost path may not rely on one.
ZERO_COST_ACCESS = {"free", "open-source"}


def load_data(path: Path = DATA_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def iter_resources(node: dict) -> Iterator[dict]:
    yield from node.get("resources", [])
    for section in node.get("sections", []):
        yield from iter_resources(section)


def problems(data: dict) -> list[str]:
    """Return every mistake in the data, in plain words."""
    found: list[str] = []
    by_id: dict[str, dict] = {}
    urls: set[str] = set()
    for item in iter_resources(data):
        label = item.get("id") or item.get("name") or "resource without id"
        missing = [field for field in REQUIRED_FIELDS if field not in item]
        found += [f"{label}: missing {field}" for field in missing]
        found += [
            f"{label}: unknown field {field}"
            for field in item
            if field not in (*REQUIRED_FIELDS, "pick")
        ]
        if missing:
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", item["id"]):
            found.append(f"{label}: id may only use lowercase letters, numbers and hyphens")
        if item["level"] not in LEVELS:
            found.append(f"{label}: level must be one of {', '.join(LEVELS)}")
        if item["access"] not in ACCESS:
            found.append(f"{label}: access must be one of {', '.join(ACCESS)}")
        if unknown := set(item["requires"]) - REQUIRES:
            found.append(f"{label}: unknown requires value {', '.join(sorted(unknown))}")
        if not re.fullmatch(r"https://[^\s()]+", item["url"]):
            found.append(f"{label}: url must start with https:// and have no spaces or brackets")
        if not item["description"].endswith("."):
            found.append(f"{label}: description must end with a full stop")
        url = item["url"].rstrip("/")
        if item["id"] in by_id:
            found.append(f"{label}: duplicate id")
        if url in urls:
            found.append(f"{label}: duplicate url")
        by_id[item["id"]] = item
        urls.add(url)

    path_ids: set[str] = set()
    for path in data.get("paths", []):
        label = path.get("id", "path without id")
        missing = [field for field in PATH_FIELDS if field not in path]
        found += [f"{label}: missing {field}" for field in missing]
        if label in path_ids:
            found.append(f"{label}: duplicate path id")
        path_ids.add(label)
        stops: set[str] = set()
        for number, step in enumerate(path.get("steps", []), start=1):
            found += [
                f"{label} step {number}: missing {field}"
                for field in STEP_FIELDS
                if field not in step
            ]
            stop = step.get("stop")
            if stop in stops:
                found.append(f"{label}: duplicate stop {stop}")
            stops.add(stop)
            for ref in step.get("resources", []):
                if ref not in by_id:
                    found.append(f"{label}: unknown resource {ref}")
                elif label == "zero-cost" and by_id[ref]["access"] not in ZERO_COST_ACCESS:
                    found.append(f"zero-cost: {ref} is not completely free")
    return found


def render_resource(item: dict) -> str:
    line = (
        f"* [{item['name']}]({item['url']}): {item['description']} "
        f"`{LEVELS[item['level']]}` `{ACCESS[item['access']]}`"
    )
    return line + (" `Editor's pick`" if item.get("pick") else "")


def render_section(section: dict, depth: int = 2) -> str:
    blocks = [f"{'#' * depth} {section['title']}"]
    if section.get("text"):
        blocks.append(section["text"])
    if section.get("resources"):
        blocks.append("\n".join(render_resource(item) for item in section["resources"]))
    blocks += [render_section(child, depth + 1) for child in section.get("sections", [])]
    return "\n\n".join(blocks)


def readme_paths(data: dict) -> list[dict]:
    return [path for path in data.get("paths", []) if not path.get("website_only")]


def render_path(path: dict, by_id: dict[str, dict]) -> str:
    lines = [f"## {path['title']}", "", path["text"].replace("{checked}", str(path["checked"])), ""]
    for number, step in enumerate(path["steps"], start=1):
        links = " and ".join(
            f"[{by_id[ref]['name']}]({by_id[ref]['url']})" for ref in step["resources"]
        )
        lines.append(f"{number}. **{step['title']}:** {links}. {step['text']}")
    return "\n".join(lines)


def anchor(title: str) -> str:
    """The anchor GitHub gives to a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def render_contents(data: dict) -> str:
    def entry(node: dict, indent: str = "") -> str:
        return f"{indent}* [{node.get('short_title', node['title'])}](#{anchor(node['title'])})"

    lines = [entry(path) for path in readme_paths(data)]
    for section in data["sections"]:
        lines.append(entry(section))
        lines += [entry(child, "  ") for child in section.get("sections", [])]
    return "\n".join(lines)


def build_readme(data: dict) -> str:
    by_id = {item["id"]: item for item in iter_resources(data)}
    text = TEMPLATE_PATH.read_text(encoding="utf-8")
    parts = {
        "contents": render_contents(data),
        "paths": "\n\n".join(render_path(path, by_id) for path in readme_paths(data)),
        "sections": "\n\n".join(render_section(section) for section in data["sections"]),
    }
    for name, value in parts.items():
        text = text.replace("{{" + name + "}}", value)
    return text.rstrip() + "\n"


def run(check: bool = False) -> int:
    """Write README.md, or only compare it. Return 0 on success."""
    data = load_data()
    if found := problems(data):
        print("data/resources.yml needs fixing:", *found, sep="\n- ", file=sys.stderr)
        return 1
    readme = build_readme(data)
    if check:
        if README_PATH.read_text(encoding="utf-8") == readme:
            print("README.md is up to date.")
            return 0
        print("README.md is out of date. Run: python scripts/build_readme.py", file=sys.stderr)
        return 1
    README_PATH.write_text(readme, encoding="utf-8", newline="\n")
    print("README.md written.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare, do not write")
    return run(check=parser.parse_args().check)


if __name__ == "__main__":
    sys.exit(main())
