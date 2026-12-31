# 1337 Noms: The Hacker Cookbook

Community-compiled hacker cookbook (`pale-shadow/1337-Noms-The-Hacker-Cookbook`, CC BY-ND 4.0). See [llms.txt](llms.txt) for the machine-readable catalog and [.admin/CONTRIBUTING.md](.admin/CONTRIBUTING.md) for the contributor guide.

## Where things live

| Folder / File | What it holds |
| --- | --- |
| `APPETIZERS/`, `BREAKFAST/`, `COOKWARE/`, `DESSERTS/`, `DRINKS/`, `ENTREES/`, `SAUCES/`, `SIDES/`, `SNACKS/` | Categorized Markdown recipes (`<handle>_<dish>.md`) and per-category `images/` + `section.tex` |
| `.admin/schema/recipe.schema.json` | JSON Schema Draft 2020-12 contract for recipe YAML frontmatter |
| `.admin/templates/recipe_skel.md` | Canonical new-recipe Markdown skeleton |
| `.admin/src/` | Python tooling (`generate_bom.py`, `populate_frontmatter.py`, `requirements.txt`) |
| `.admin/latex/` | LaTeX preamble, frontmatter, backmatter, and PDF book build files |
| `.admin/CONTRIBUTING.md` & `.github/CONTRIBUTING.md` | Contributor guide and Issue-First submission policy |
| `.github/ISSUE_TEMPLATE/` | Structured GitHub Issue Forms (`new-recipe.yml`, `maintenance.yml`, `config.yml`) |
| `.github/workflows/` | CI workflows (`markdown.yml`, `pr-policy.yml`) |
| `skills/submit-recipe/` | Portable agent skill (`SKILL.md`) and validator (`scripts/validate_submission.py`) for machine-assisted recipe submissions |
| `skills/triage-recipe-issue/` | Portable agent skill (`SKILL.md`) and converter (`scripts/issue_to_recipe.py`) for turning `New Recipe` issues into PRs |
| `CREDITS.md` | Contributor attribution table |
| `skills/backfill-frontmatter/` | Portable agent skill (`SKILL.md`) and read-only auditor (`scripts/audit_legacy_recipes.py`) for backfilling legacy YAML frontmatter |

## Route by task

| If | Go to | Then verify with |
| --- | --- | --- |
| adding a new recipe | follow [skills/submit-recipe/SKILL.md](skills/submit-recipe/SKILL.md) (open a `New Recipe` issue first, then copy [.admin/templates/recipe_skel.md](.admin/templates/recipe_skel.md)) | `skills/submit-recipe/scripts/validate_submission.py` + `markdownlint` |
| converting a `New Recipe` issue into a PR | follow [skills/triage-recipe-issue/SKILL.md](skills/triage-recipe-issue/SKILL.md) and run `skills/triage-recipe-issue/scripts/issue_to_recipe.py` | `skills/submit-recipe/scripts/validate_submission.py` + `markdownlint` |
| editing repo docs, CI, or tooling | open a `Maintenance / Improvement` issue and keep changes separate from recipe PRs | `markdownlint` + `python3 -m py_compile .admin/src/*.py` |
| building the LaTeX book | [.admin/latex/](.admin/latex/) and [.admin/Makefile.am](.admin/Makefile.am) | `.admin/bin/generate_book.sh` |
| deep repo architecture context | [.gemini/CONTEXT.md](.gemini/CONTEXT.md) | current directory tree |
| backfilling legacy recipe YAML frontmatter | follow [skills/backfill-frontmatter/SKILL.md](skills/backfill-frontmatter/SKILL.md) and run `skills/backfill-frontmatter/scripts/audit_legacy_recipes.py` | `skills/submit-recipe/scripts/validate_submission.py` + `markdownlint` |

## Core rules

1. **Issue-first & scoped PRs:** Every non-bot PR must link an issue (`Closes #N` or `Relates to #N`) created from an issue template. Add at most **1 new recipe per PR**, and never mix new recipes with `.admin/` or `.github/` administrative changes.
2. **Schema compliance:** All new recipes must start with valid YAML frontmatter conforming to `.admin/schema/recipe.schema.json` and include `## Ingredients` and `## Instructions`.
3. **Environment standards:** Activate Python virtualenvs with POSIX `.` (not `source`), keep `markdownlint` clean against `.github/.markdownlint.json`, and prefer `vi` in command-line editing instructions.
