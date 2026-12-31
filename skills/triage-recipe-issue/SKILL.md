---
name: triage-recipe-issue
description: >-
  Converts a human-submitted GitHub "New Recipe" Issue Form into a validated,
  single-recipe Pull Request on 1337-Noms-The-Hacker-Cookbook. Use when triaging
  open issues labeled "new recipe" on behalf of maintainers or GitHub /agents.
---

# Triage Recipe Issue (Issue-to-PR Workflow)

Follow this procedure when converting a human contributor's **Option 1 (`New Recipe` GitHub Issue)** into a single-recipe Pull Request on `pale-shadow/1337-Noms-The-Hacker-Cookbook`.

## Guardrails

- **Never Guess Missing Required Fields:** If `title`, `author`, `category`, `ingredients`, or `instructions` is missing or placeholder text (e.g., `_No response_`), **stop** and post a polite clarification comment on the issue instead of inventing content.
- **Preserve Human Attribution & Voice:** Credit the human submitter in YAML `author` (and `CREDITS.md` if new). Keep their story/notes intact while normalizing Markdown list syntax for `markdownlint`.
- **One Recipe Per PR:** Open a dedicated branch from `main` containing only the single recipe (and optional `CREDITS.md` / recipe image), linked via `Closes #<issue-number>`.

## Step 1: Inspect & Parse the Issue

Fetch the issue JSON or pass `--issue <number>` to the converter script in `--dry-run` mode:

```bash
python3 skills/triage-recipe-issue/scripts/issue_to_recipe.py --issue <number> --dry-run
```

Or test against a saved issue body file offline:

```bash
python3 skills/triage-recipe-issue/scripts/issue_to_recipe.py --body-file /tmp/issue.md --date YYYY-MM-DD --dry-run
```

If the script exits non-zero reporting missing required sections, comment on the issue asking the author for the missing details and stop.

## Step 2: Create Branch & Generate Recipe File

1. Branch from up-to-date `main`:

   ```bash
   git checkout -b recipe/issue-<number>-<slug> main
   ```

2. Write the recipe file into the target category directory:

   ```bash
   python3 skills/triage-recipe-issue/scripts/issue_to_recipe.py --issue <number> --write
   ```

3. If the author is not yet listed in [CREDITS.md](../../CREDITS.md), append their handle and dish title to the contributor list.

## Step 3: Validate Locally

Run both the schema validator and `markdownlint` before committing:

```bash
python3 skills/submit-recipe/scripts/validate_submission.py <CATEGORY>/<handle>_<dish>.md
npx -y markdownlint-cli -c .github/.markdownlint.json <CATEGORY>/<handle>_<dish>.md CREDITS.md
```

Fix any formatting issues (e.g., blank lines around headings/lists or ordered list numbering `1.`, `2.`, `3.`) before pushing.

## Step 4: Push & Open Linked PR

Commit using `n0ctilucent` credentials (or the active bot identity) and open a PR using [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) with `Closes #<number>`:

```bash
gh pr create --repo pale-shadow/1337-Noms-The-Hacker-Cookbook \
  --base main \
  --head recipe/issue-<number>-<slug> \
  --title "Add recipe: <Recipe Title>" \
  --body "## Linked Issue

Closes #<number>

## PR Type

- [x] New Recipe (1 recipe per PR; linked to a **New Recipe** issue)
- [ ] Recipe Update
- [ ] Administrative / Docs / CI / Tooling

## Summary

- Converts Issue #<number> into \`<CATEGORY>/<handle>_<dish>.md\` on behalf of <author>.

## Policy & Quality Checklist

- [x] Linked issue was created using the appropriate issue template (#<number>)
- [x] Scope is clean (one recipe per PR; no \`.admin/\` or \`.github/\` changes)
- [x] Recipe YAML frontmatter conforms to \`.admin/schema/recipe.schema.json\`
- [x] \`CREDITS.md\` updated (if new contributor)
- [x] \`Lint markdown\` and \`PR Policy & Recipe Validation\` checks pass"
```
