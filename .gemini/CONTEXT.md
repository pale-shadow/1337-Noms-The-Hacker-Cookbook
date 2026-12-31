# Repository Context: 1337-Noms-The-Hacker-Cookbook

## Project Overview

This repository houses a community-compiled hacker cookbook (`pale-shadow/1337-Noms-The-Hacker-Cookbook`) built with Markdown recipe files and a LaTeX PDF publication pipeline. Build automation uses Autotools (`configure.ac`, `.admin/Makefile.am`) targeting Debian/Ubuntu and OpenBSD.

## Directory Architecture

- `/` (Top-Level): Categorized Markdown recipe folders (`APPETIZERS/`, `BREAKFAST/`, `COOKWARE/`, `DESSERTS/`, `DRINKS/`, `ENTREES/`, `SAUCES/`, `SIDES/`, `SNACKS/`), plus `AGENTS.md`, `llms.txt`, `README.md`, and `CREDITS.md`.
- `/.admin/`: Central administrative directory:
  - `.admin/latex/`: LaTeX preamble (`preamble.tex`), `ifmtarg.tex`, `frontmatter/`, `mainmatter/`, and `backmatter/`.
  - `.admin/schema/recipe.schema.json`: JSON Schema Draft 2020-12 contract for recipe YAML frontmatter.
  - `.admin/templates/recipe_skel.md`: Canonical recipe Markdown starter template.
  - `.admin/src/`: Python utilities (`generate_bom.py`, `populate_frontmatter.py`, `requirements.txt`).
  - `.admin/bin/`: Helper scripts (`generate_book.sh`, `formatting.sh`).
- `/.github/`: Issue Forms (`ISSUE_TEMPLATE/`), `PULL_REQUEST_TEMPLATE.md`, `CONTRIBUTING.md`, `CODEOWNERS`, `renovate.json`, `.markdownlint.json`, and CI workflows (`workflows/markdown.yml`, `workflows/pr-policy.yml`).

## Operational Guidelines

### 1. Build System & Environments

- **Autotools:** Build lifecycle changes belong in `.admin/configure.ac` (Autoconf >= 2.72) and `.admin/Makefile.am`.
- **Python:** Use a virtual environment via `$(PYTHON)` in `.admin/Makefile.am` and activate with the POSIX `.` operator (do not use `source`).
- **OpenBSD:** Requires `pkg_add git-lfs` and `TEXMFHOME` configured for local TeX style files.

### 2. Documentation, Policy & Formatting Rules

- **Issue-First PR Policy:** Every non-bot PR must link an issue (`Closes #N` or `Relates to #N`) created from an issue template. Limit recipe PRs to 1 new recipe per PR and keep them separate from `.admin/` and `.github/` changes.
- **Metadata:** New recipes must begin with valid YAML frontmatter matching `.admin/schema/recipe.schema.json` and include `## Ingredients` and `## Instructions`.
- **Linting:** All Markdown files must pass `markdownlint-cli` with `.github/.markdownlint.json`.
- **Editor Standards:** Prefer `vi` when documenting command-line text editing steps.
- **License:** Content is published under `CC BY-ND 4.0` (`LICENSE`).

### 3. Auxiliary Tooling Workflow

- **BOM Generation:** `.admin/src/generate_bom.py` scans recipe directories and outputs an aggregate Bill of Materials (`BOM.md`) without cross-reference markers.
- **AI Metadata Injection:** `.admin/src/populate_frontmatter.py` uses `google-genai` to infer missing YAML metadata and reads `CREDITS.md` for attribution.
