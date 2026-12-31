---
name: backfill-frontmatter
description: >-
  Audits and safely backfills YAML frontmatter onto legacy Markdown recipes in
  1337-Noms-The-Hacker-Cookbook without misattributing authors or altering original
  recipe prose. Use when migrating older frontmatter-free recipes under a Maintenance issue.
---

# Backfill Frontmatter (Legacy Recipe Migration)

Follow this procedure when adding YAML frontmatter to legacy recipes in `pale-shadow/1337-Noms-The-Hacker-Cookbook` that predate [.admin/schema/recipe.schema.json](../../.admin/schema/recipe.schema.json).

## Guardrails

- **Never Misattribute Authorship:** Resolve the original human contributor from `# H1` / body `@handle` mentions, [CREDITS.md](../../CREDITS.md), filename prefix (`<handle>_<dish>.md`), and `git log --diff-filter=A`. **Never** default `author` to your own bot/operator handle.
- **Zero Prose Rewriting:** Prepend *only* the `--- ... ---` YAML frontmatter block (followed by a single blank line) above the existing `# H1` title. Never prepend blank skeleton headings (`## Ingredients` / `## Instructions`) and never rewrite the contributor's story, humor, or steps.
- **Small, Issue-Backed Batches:** Backfill in small reviewable batches (e.g., one category folder per PR, 5–10 files max) linked to a `[Maintenance]` issue (`Closes #<n>` or `Relates to #<n>`). Remember: updating existing recipes (`M` in git diff) does not violate the 1-*new*-recipe-per-PR rule in `pr-policy.yml`, provided no new recipes or `.admin/`/`.github/` edits are mixed in, or scope purely as a legacy-metadata maintenance PR.

## Step 1: Audit Legacy Recipes (Read-Only)

Run the read-only auditor across a single category (or the full repo) to list files missing frontmatter alongside their evidence-backed author and first-commit date:

```bash
python3 skills/backfill-frontmatter/scripts/audit_legacy_recipes.py --category APPETIZERS
```

For machine-readable JSON output:

```bash
python3 skills/backfill-frontmatter/scripts/audit_legacy_recipes.py --category APPETIZERS --json
```

## Step 2: Open or Link a Maintenance Issue

Ensure a `[Maintenance]` GitHub issue exists for the category/batch before creating a branch:

```bash
git checkout -b chore/backfill-frontmatter-<category> main
```

## Step 3: Prepend Validated Frontmatter

For each recipe in the batch:

1. Read the full recipe file to extract accurate `title`, `author`, `date` (use first-commit date from `audit_legacy_recipes.py` when known), `prep_time`, `cook_time`, `yield`, `difficulty` (`low` | `medium` | `high`), `tags`, and `hardware`.
2. Prepend **only** the `--- ... ---` YAML block and one blank line before the existing `# H1`.
3. If the legacy recipe lacks `## Ingredients` or `## Instructions` headings required by `pr-policy.yml`, promote its existing section labels to `## Ingredients` / `## Instructions` minimally without altering any ingredient quantities or instruction prose.

## Step 4: Validate Every Modified File

Run both the schema validator and `markdownlint` across all touched files before committing:

```bash
python3 skills/submit-recipe/scripts/validate_submission.py <CATEGORY>/*.md
npx -y markdownlint-cli -c .github/.markdownlint.json <CATEGORY>/*.md
git diff --stat
```

Verify `git diff` shows **only** the added YAML frontmatter (and minimal heading normalization if needed) with zero deleted prose.

## Step 5: Push & Open Maintenance PR

Commit under `n0ctilucent` and open a PR using [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) (`[x] Recipe Update`, linked to the `[Maintenance]` issue).
