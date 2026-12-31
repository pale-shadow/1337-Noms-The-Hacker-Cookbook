#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2016-2026 Franklin Diaz and the 1337 Noms Contributors
# SPDX-License-Identifier: MIT
"""Read-only auditor for legacy recipes missing YAML frontmatter."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CATEGORIES = (
    "APPETIZERS",
    "BREAKFAST",
    "COOKWARE",
    "DESSERTS",
    "DRINKS",
    "ENTREES",
    "SAUCES",
    "SIDES",
    "SNACKS",
)


def find_repo_root(start: Path) -> Path:
    for parent in [start, *start.parents]:
        if (parent / "CREDITS.md").is_file() and (parent / ".admin").is_dir():
            return parent
    return start


def load_credits_handles(credits_path: Path) -> list[str]:
    if not credits_path.is_file():
        return []
    text = credits_path.read_text(encoding="utf-8", errors="ignore")
    handles = re.findall(r"@([A-Za-z0-9_]+)", text)
    seen: dict[str, str] = {}
    for h in handles:
        low = h.lower()
        if low not in seen:
            seen[low] = f"@{h}"
    return list(seen.values())


def git_first_commit(repo_root: Path, rel_path: Path) -> tuple[str, str]:
    try:
        out = subprocess.check_output(
            [
                "git",
                "-C",
                str(repo_root),
                "log",
                "--diff-filter=A",
                "--follow",
                "--format=%cs|%an",
                "--",
                str(rel_path),
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return "", ""
    if not out:
        return "", ""
    last_line = out.splitlines()[-1]
    date_part, _, author_part = last_line.partition("|")
    return date_part.strip(), author_part.strip()


def infer_author(rel_path: Path, text: str, credits_handles: list[str], git_author: str) -> tuple[str, str]:
    # 1. Explicit Credit / Author line in body
    credit_match = re.search(r"(?im)^(?:-\s*)?(?:credit|author|creator|by):\s*(.+)$", text)
    if credit_match:
        return credit_match.group(1).strip(), "body-credit"

    # 2. @handle in H1 heading
    h1_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    if h1_match:
        handle_in_h1 = re.search(r"\\?@([A-Za-z0-9_]+)", h1_match.group(1))
        if handle_in_h1:
            return f"@{handle_in_h1.group(1)}", "h1-handle"

    # 3. Match filename stem prefix against CREDITS.md handles
    stem_low = rel_path.stem.lower()
    for handle in sorted(credits_handles, key=len, reverse=True):
        bare = handle.lstrip("@").lower()
        if stem_low.startswith((bare + "_", bare + "-", bare + "s_", bare + "s-")):
            return handle, "credits+filename"

    # 4. Fallback to filename prefix before first '_' or '-'
    if "_" in rel_path.stem or "-" in rel_path.stem:
        prefix = re.split(r"[_-]", rel_path.stem, maxsplit=1)[0]
        if len(prefix) > 2 and not prefix.isdigit() and prefix.lower() not in {"hack", "keto", "acai"}:
            return f"@{prefix}", "filename-prefix"

    if git_author:
        return git_author, "git-log"
    return "UNKNOWN", "unresolved"


def audit_repo(repo_root: Path, categories: list[str]) -> list[dict[str, object]]:
    credits_handles = load_credits_handles(repo_root / "CREDITS.md")
    records: list[dict[str, object]] = []

    for cat in categories:
        cat_dir = repo_root / cat
        if not cat_dir.is_dir():
            continue
        for md_file in sorted(cat_dir.glob("*.md")):
            rel = md_file.relative_to(repo_root)
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            has_fm = bool(re.match(r"^---\n.*?\n---\n", text, re.DOTALL))
            if has_fm:
                continue
            h1_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
            title = h1_match.group(1).strip().replace("\\@", "@") if h1_match else md_file.stem
            first_date, git_author = git_first_commit(repo_root, rel)
            author, source = infer_author(rel, text, credits_handles, git_author)
            has_ingredients = bool(re.search(r"(?i)^##\s+Ingredients\b", text, re.MULTILINE))
            has_instructions = bool(re.search(r"(?i)^##\s+Instructions\b", text, re.MULTILINE))
            records.append(
                {
                    "path": rel.as_posix(),
                    "category": cat,
                    "inferred_title": title,
                    "inferred_author": author,
                    "author_source": source,
                    "first_commit_date": first_date or "YYYY-MM-DD",
                    "has_ingredients_h2": has_ingredients,
                    "has_instructions_h2": has_instructions,
                }
            )
    return records


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Audit legacy recipes missing YAML frontmatter.")
    parser.add_argument(
        "-c",
        "--category",
        action="append",
        help="Restrict scan to one or more categories (e.g., ENTREES)",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON array")
    args = parser.parse_args(argv[1:])

    repo_root = find_repo_root(Path.cwd())
    if args.category:
        target_cats = [c.strip().upper() for c in args.category]
        invalid = [c for c in target_cats if c not in CATEGORIES]
        if invalid:
            print(f"[FAIL] Unknown category: {', '.join(invalid)}", file=sys.stderr)
            return 1
    else:
        target_cats = list(CATEGORIES)

    records = audit_repo(repo_root, target_cats)
    if args.json:
        print(json.dumps(records, indent=2))
        return 0

    print(f"Found {len(records)} legacy recipe(s) without YAML frontmatter:\n")
    for rec in records:
        flags = []
        if not rec["has_ingredients_h2"]:
            flags.append("no-##-Ingredients")
        if not rec["has_instructions_h2"]:
            flags.append("no-##-Instructions")
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        print(
            f"- {rec['path']}: author={rec['inferred_author']} ({rec['author_source']}), "
            f"date={rec['first_commit_date']}{flag_str}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
