# Repository Layout & Python Test Coverage Plan

This document captures proposed structural improvements and Python test coverage standards for `pale-shadow/1337-Noms-The-Hacker-Cookbook`.

## 1. Current Pain Points

- Tooling is hidden under `.admin/` alongside Autotools artifacts and a stale `.admin/tex/` directory.
- Python code is split across `.admin/src/` and `skills/submit-recipe/scripts/` with no shared package, `pyproject.toml`, or test suite.
- Validation logic is duplicated between `.github/workflows/pr-policy.yml` and `skills/submit-recipe/scripts/validate_submission.py`.
- `CONTRIBUTING.md` is duplicated in `.admin/CONTRIBUTING.md` and `.github/CONTRIBUTING.md`.
- Binary build output (`hacker_cookbook.pdf`, ~72 MB) and obsolete files (`ifmtarg.ins`, `.whitesource`) sit at the repository root.

## 2. Recommended Target Layout

Keep the 9 recipe category folders (`APPETIZERS/` through `SNACKS/`) at the repository root so existing GitHub URLs and external manifests remain unbroken, while consolidating tooling into visible, testable directories:

```text
1337-Noms-The-Hacker-Cookbook/
├── APPETIZERS/ ... SNACKS/        # Categorized recipes (kept at root for URL stability)
├── AGENTS.md, CLAUDE.md, GEMINI.md, llms.txt, README.md, CREDITS.md, LICENSE
├── pyproject.toml                 # Dependencies, pytest, coverage, ruff configuration
├── cookbook_tools/                # Standard Python package (replaces .admin/src/)
│   ├── __init__.py
│   ├── schema.py                  # Shared frontmatter parser + JSON Schema validator
│   ├── validate_recipe.py         # Single CLI validator used by CI, humans, and skills
│   ├── generate_bom.py
│   └── populate_frontmatter.py
├── tests/                         # Offline unit & CLI test suite (mocked Gemini API)
│   ├── conftest.py
│   ├── test_validate_recipe.py
│   ├── test_generate_bom.py
│   └── test_populate_frontmatter.py
├── book/                          # LaTeX sources & build scripts (replaces .admin/latex & .admin/bin)
├── schema/                        # recipe.schema.json
├── templates/                     # recipe_skel.md
├── skills/submit-recipe/SKILL.md  # Invokes `python -m cookbook_tools.validate_recipe`
└── .github/                       # Single CONTRIBUTING.md, ISSUE_TEMPLATE/, workflows/
```

### Companion Cleanups

- Remove stale files: root `ifmtarg.ins`, `.whitesource`, leftover `.admin/tex/`, and duplicate `.admin/CONTRIBUTING.md` (retain `.github/CONTRIBUTING.md` as the single source).
- Publish compiled `hacker_cookbook.pdf` builds via GitHub Releases instead of committing large PDFs to Git/LFS.

## 3. Known Python Bugs to Remediate

### `.admin/src/generate_bom.py`

- Default `--exclude` (`['.admin', '.git', '.venv', 'venv']`) does not exclude `skills/`, causing it to scan `skills/submit-recipe/SKILL.md`.
- `parse_recipe_file()` returns an empty list for legacy recipes without YAML frontmatter, skipping ~60+ existing recipes.
- `.admin/Makefile.am` invokes `generate_bom.py -d ../recipes`, whereas the script accepts `-b/--base-dir` (no `-d` flag exists).

### `.admin/src/populate_frontmatter.py`

- Hardcodes `"author": "devsecfranklin"` inside the prompt example, risking misattribution of other contributors' recipes.
- Does not exclude `skills/` and does not validate extracted JSON against `.admin/schema/recipe.schema.json`.
- Calls `exit(1)` directly inside `setup_gemini()` instead of raising an exception, making unit testing harder.

## 4. Python Test Coverage Plan

Add `pyproject.toml` with dev dependencies (`pytest`, `pytest-cov`, `ruff`) and enforce **>= 85% coverage** completely offline (zero live API calls):

| Test Module | Coverage Targets |
| --- | --- |
| `tests/test_validate_recipe.py` | Valid recipe; missing frontmatter; invalid YAML; invalid `difficulty` enum; bad `date` format vs PyYAML `datetime.date` coercion; missing `# H1`, `## Ingredients`, or `## Instructions`; wrong category folder; non-`.md` file; CLI exit codes (`0` vs `1`). |
| `tests/test_generate_bom.py` | `sanitize_text()` stripping `{#ref}`, `[@ref]`, `\ref{}`, `\label{}`, `\cref{}`; `parse_recipe_file()` with subheadings (`###`), stopping at `## Instructions`, and legacy frontmatter-free recipes; `main()` excluding `skills/` and hidden dirs, deduplication/sorting, and empty-BOM fallback. |
| `tests/test_populate_frontmatter.py` | Mocked `genai.Client`: valid JSON extraction, fenced code-block stripping, API failure returning `None`, skipping already-populated recipes (`title` set), skipping invalid YAML or missing frontmatter, schema validation of extracted output, missing `GEMINI_API_KEY` handling. |

### CI Upgrade (`.github/workflows/pr-policy.yml`)

Replace the `py_compile` check in the `python-check` job with:

```bash
ruff check .
pytest --cov=cookbook_tools --cov-report=term-missing --cov-fail-under=85
```

## 5. GitHub Agents Integration (`/agents`)

To let GitHub's hosted coding agents (`https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/agents`) turn assigned `new recipe` and `maintenance` issues into policy-compliant PRs automatically:

- **Repository instructions (`.github/copilot-instructions.md`):** Point to `AGENTS.md` as the single source of truth and restate mandatory gates (Issue-First `Closes #N` / `Relates to #N`, 1 recipe per PR, no mixing recipes with tooling/CI changes, human attribution rules, and local `markdownlint` + `pytest` verification).
- **Path-scoped instructions (`.github/instructions/`):**
  - `recipes.instructions.md` (`applyTo` the 9 category folders): enforces `skills/submit-recipe/SKILL.md`, `recipe.schema.json`, and required Markdown headings.
  - `python.instructions.md` (`applyTo: "**/*.py"`): enforces `ruff check .`, offline `pytest --cov` (mocked Gemini client), and POSIX `.` venv activation.
- **Pre-provisioned sandbox (`.github/workflows/copilot-setup-steps.yml`):** Pre-installs Python (`pyproject.toml` `[dev]` dependencies: `PyYAML`, `jsonschema`, `google-genai`, `pytest`, `pytest-cov`, `ruff`) and Node `markdownlint-cli` so agent sessions can validate everything offline inside the sandbox.
- **Role-specific custom agents (`.github/agents/`):**
  - `recipe-intake.agent.md`: handles `new recipe` issues end-to-end (writes `<CATEGORY>/<handle>_<dish>.md`, runs validator + `markdownlint`, opens single-recipe PR with `Closes #<issue>`).
  - `cookbook-maintainer.agent.md`: handles `maintenance` issues across `cookbook_tools/`, `tests/`, `book/`, and `.github/` with `ruff` + `pytest --cov`, keeping recipe files untouched.

## 6. Phased Rollout (Issue-First)

1. **Phase 1 — Python Tests, Bug Fixes & GitHub Agents Sandbox:** Open/work under `#155` to add `pyproject.toml`, `tests/`, fix `generate_bom.py` and `populate_frontmatter.py`, wire `ruff` + `pytest --cov` into CI, and add `.github/copilot-instructions.md` + `.github/workflows/copilot-setup-steps.yml`.
2. **Phase 2 — Layout Refactor & Custom Agents:** Migrate `.admin/src/` to `cookbook_tools/`, `.admin/latex/` to `book/`, deduplicate `CONTRIBUTING.md`, remove stale artifacts, and add `.github/instructions/*.instructions.md` and `.github/agents/*.agent.md` targeting the final paths.
