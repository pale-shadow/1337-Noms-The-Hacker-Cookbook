#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2016-2026 Franklin Diaz and the 1337 Noms Contributors
# SPDX-License-Identifier: MIT
"""Validate a recipe Markdown submission against repo schema and structure rules."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import jsonschema
    import yaml
except ImportError as exc:
    print(f"[!] Missing dependency ({exc}). Install with: pip install PyYAML jsonschema", file=sys.stderr)
    sys.exit(2)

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


def find_repo_root(start: Path) -> Path:
    for parent in [start, *start.parents]:
        if (parent / ".admin" / "schema" / "recipe.schema.json").is_file():
            return parent
    raise FileNotFoundError("Could not locate .admin/schema/recipe.schema.json from current path.")


def validate_file(recipe_path: Path, schema: dict, repo_root: Path) -> list[str]:
    errors: list[str] = []
    resolved = recipe_path.resolve()

    if not resolved.is_file():
        return [f"File not found: {recipe_path}"]

    try:
        rel = resolved.relative_to(repo_root.resolve())
        category = rel.parts[0] if len(rel.parts) > 1 else ""
        if category not in CATEGORIES:
            errors.append(
                f"{rel}: must be placed inside a valid category folder ({', '.join(sorted(CATEGORIES))})."
            )
    except ValueError:
        rel = recipe_path

    if resolved.suffix != ".md":
        errors.append(f"{rel}: recipe file must use the .md extension.")

    text = resolved.read_text(encoding="utf-8", errors="ignore")
    fm_match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not fm_match:
        errors.append(f"{rel}: missing required YAML frontmatter block.")
    else:
        try:
            data = yaml.safe_load(fm_match.group(1))
        except Exception as exc:
            errors.append(f"{rel}: invalid YAML frontmatter ({exc}).")
            data = None
        if isinstance(data, dict):
            if hasattr(data.get("date"), "isoformat"):
                data["date"] = data["date"].isoformat()
            try:
                jsonschema.validate(instance=data, schema=schema)
            except jsonschema.ValidationError as exc:
                errors.append(f"{rel}: frontmatter schema error: {exc.message}")
            date_val = data.get("date", "")
            if isinstance(date_val, str) and not re.match(r"^\d{4}-\d{2}-\d{2}$", date_val):
                errors.append(f"{rel}: 'date' must use YYYY-MM-DD format (got {date_val!r}).")
        elif data is not None:
            errors.append(f"{rel}: YAML frontmatter must be a mapping/object.")

    if not re.search(r"^#\s+.+", text, re.MULTILINE):
        errors.append(f"{rel}: missing top-level '# H1' recipe title.")
    if not re.search(r"(?i)^##\s+Ingredients\b", text, re.MULTILINE):
        errors.append(f"{rel}: missing '## Ingredients' section.")
    if not re.search(r"(?i)^##\s+Instructions\b", text, re.MULTILINE):
        errors.append(f"{rel}: missing '## Instructions' section.")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: validate_submission.py <path/to/recipe.md> [...]", file=sys.stderr)
        return 1

    repo_root = find_repo_root(Path.cwd())
    schema = json.loads((repo_root / ".admin" / "schema" / "recipe.schema.json").read_text(encoding="utf-8"))

    all_errors: list[str] = []
    for arg in argv[1:]:
        path = Path(arg)
        errs = validate_file(path, schema, repo_root)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"[OK] {arg}: passed schema and structure checks.")

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
