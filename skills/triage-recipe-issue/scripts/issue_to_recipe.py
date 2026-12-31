#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2016-2026 Franklin Diaz and the 1337 Noms Contributors
# SPDX-License-Identifier: MIT
"""Convert a rendered GitHub 'New Recipe' Issue Form body into a recipe Markdown file."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

CATEGORIES = {
    "APPETIZERS",
    "BREAKFAST",
    "COOKWARE",
    "DESSERTS",
    "DRINKS",
    "ENTREES",
    "SAUCES",
    "SIDES",
    "SNACKS",
}

HEADING_MAP = {
    "recipe title": "title",
    "author / handle": "author",
    "category": "category",
    "prep time (minutes)": "prep_time",
    "cook time (minutes)": "cook_time",
    "yield / servings": "yield",
    "difficulty": "difficulty",
    "tags": "tags",
    "hardware / equipment": "hardware",
    "story / intro": "description",
    "ingredients": "ingredients",
    "instructions": "instructions",
    "serving tips / pairings": "tips",
}


def slugify(value: str) -> str:
    cleaned = re.sub(r"^@", "", value.strip())
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", cleaned).strip("_").lower()
    return cleaned or "contributor"


def parse_issue_form(body: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current_key: str | None = None

    for raw_line in body.splitlines():
        heading_match = re.match(r"^###\s+(.+?)\s*$", raw_line)
        if heading_match:
            label = heading_match.group(1).strip().lower()
            current_key = HEADING_MAP.get(label)
            if current_key:
                sections[current_key] = []
            continue
        if current_key is not None:
            sections[current_key].append(raw_line)

    parsed: dict[str, str] = {}
    for key, lines in sections.items():
        val = "\n".join(lines).strip()
        if val in ("_No response_", "None"):
            val = ""
        parsed[key] = val
    return parsed


def parse_nonneg_int(raw: str) -> int:
    if not raw:
        return 0
    match = re.search(r"\d+", raw)
    return int(match.group(0)) if match else 0


def split_csv(raw: str) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in re.split(r"[,\n]", raw) if item.strip()]


def normalize_bullets(raw: str) -> str:
    out: list[str] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if re.match(r"^[-*•]\s+", stripped):
            out.append("- " + re.sub(r"^[-*•]\s+", "", stripped))
        elif stripped.startswith("#"):
            out.append(stripped)
        else:
            out.append(f"- {stripped}")
    return "\n".join(out)


def normalize_numbered(raw: str) -> str:
    out: list[str] = []
    idx = 1
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        cleaned = re.sub(r"^\d+[.)]\s+", "", stripped)
        out.append(f"{idx}. {cleaned}")
        idx += 1
    return "\n".join(out)


def fetch_issue(repo: str, number: int) -> tuple[str, str]:
    cmd = [
        "gh",
        "issue",
        "view",
        str(number),
        "--repo",
        repo,
        "--json",
        "body,createdAt",
    ]
    raw = subprocess.check_output(cmd, text=True)
    payload = json.loads(raw)
    created = (payload.get("createdAt") or "")[:10] or dt.date.today().isoformat()
    return payload.get("body") or "", created


def render_recipe(fields: dict[str, str], date_str: str) -> tuple[Path, str]:
    missing = [
        k for k in ("title", "author", "category", "ingredients", "instructions") if not fields.get(k)
    ]
    if missing:
        raise ValueError(
            f"Issue form is missing required field(s): {', '.join(missing)}. "
            "Comment on the issue to request clarification instead of guessing."
        )

    category = fields["category"].strip().upper()
    if category not in CATEGORIES:
        raise ValueError(f"Invalid category {category!r}; expected one of {sorted(CATEGORIES)}.")

    difficulty = (fields.get("difficulty") or "low").strip().lower()
    if difficulty not in {"low", "medium", "high"}:
        difficulty = "low"

    frontmatter: dict[str, object] = {
        "title": fields["title"].strip(),
        "author": fields["author"].strip(),
        "date": date_str,
        "prep_time": parse_nonneg_int(fields.get("prep_time", "")),
        "cook_time": parse_nonneg_int(fields.get("cook_time", "")),
    }
    if fields.get("yield"):
        frontmatter["yield"] = fields["yield"].strip()
    frontmatter["difficulty"] = difficulty
    tags = split_csv(fields.get("tags", ""))
    if tags:
        frontmatter["tags"] = tags
    hardware = split_csv(fields.get("hardware", ""))
    if hardware:
        frontmatter["hardware"] = hardware

    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True).strip()

    parts = [
        "---",
        fm_yaml,
        "---",
        "",
        f"# {fields['title'].strip()}",
    ]
    if fields.get("description"):
        parts.extend(["", fields["description"].strip()])

    parts.extend([
        "",
        "## Ingredients",
        "",
        normalize_bullets(fields["ingredients"]),
        "",
        "## Instructions",
        "",
        normalize_numbered(fields["instructions"]),
    ])

    if fields.get("tips"):
        parts.extend([
            "",
            "## Tips",
            "",
            normalize_bullets(fields["tips"]),
        ])

    content = "\n".join(parts) + "\n"
    handle_slug = slugify(fields["author"].split()[0])
    dish_slug = slugify(fields["title"])
    rel_path = Path(category) / f"{handle_slug}_{dish_slug}.md"
    return rel_path, content


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Convert a New Recipe GitHub issue into Markdown.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--issue", type=int, help="GitHub issue number")
    src.add_argument("--body-file", type=Path, help="Path to saved issue Markdown body")
    parser.add_argument(
        "--repo",
        default="pale-shadow/1337-Noms-The-Hacker-Cookbook",
        help="GitHub owner/repo (default: pale-shadow/1337-Noms-The-Hacker-Cookbook)",
    )
    parser.add_argument("--date", default="", help="Override YYYY-MM-DD submission date")
    parser.add_argument("--output", type=Path, default=None, help="Override output recipe file path")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Print target path and rendered Markdown")
    mode.add_argument("--write", action="store_true", help="Write rendered Markdown to disk")
    args = parser.parse_args(argv[1:])

    if args.issue is not None:
        body, default_date = fetch_issue(args.repo, args.issue)
    else:
        body = args.body_file.read_text(encoding="utf-8")
        default_date = dt.date.today().isoformat()

    date_str = args.date or default_date
    try:
        fields = parse_issue_form(body)
        rel_path, content = render_recipe(fields, date_str)
    except ValueError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    out_path = args.output or rel_path
    if args.write:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print(f"[OK] Wrote {out_path}")
    else:
        print(f"# Target path: {out_path}")
        print(content, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
