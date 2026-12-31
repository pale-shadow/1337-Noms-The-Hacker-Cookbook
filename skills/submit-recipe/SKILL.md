---
name: submit-recipe
description: >-
  Guides AI agents submitting a recipe to 1337-Noms-The-Hacker-Cookbook on behalf
  of a human contributor. Use when formatting, validating, opening the required
  New Recipe issue, and creating a single-recipe Pull Request.
---

# Submit Recipe (Agent Workflow)

Follow this procedure whenever submitting a recipe to `pale-shadow/1337-Noms-The-Hacker-Cookbook` on behalf of a human contributor.

## Guardrails

- **Issue-First:** Open a `New Recipe` GitHub issue before opening a PR.
- **One Recipe Per PR:** Add at most one new recipe file per PR. Never mix recipe submissions with `.admin/` or `.github/` administrative changes.
- **Human Attribution:** Always credit the human contributor in YAML `author` (and `CREDITS.md` if new). Never invent missing attribution or personal preferences—ask the human first.

## Step 1: Intake & Metadata

Collect the following fields from the human's recipe (ask if `title`, `author`, or `category` is ambiguous):

| Field | Requirement | Example |
| --- | --- | --- |
| `title` | Required string | `"Two-Serving Pork Pozole Blanco (1 Can of Hominy)"` |
| `author` | Required handle or name | `"@thedevilsvoice"` |
| `date` | Required `YYYY-MM-DD` | `"2026-12-31"` |
| `category` | One of the 9 top-level folders | `ENTREES` |
| `prep_time` / `cook_time` | Non-negative integers (minutes) | `15` / `75` |
| `yield` | Servings string | `"2 large bowls"` |
| `difficulty` | `low`, `medium`, or `high` | `"low"` |
| `tags` / `hardware` | Arrays of short strings | `["pork", "soup"]` / `["blender"]` |

Valid categories: `APPETIZERS`, `BREAKFAST`, `COOKWARE`, `DESSERTS`, `DRINKS`, `ENTREES`, `SAUCES`, `SIDES`, `SNACKS`.

## Step 2: Create the New Recipe Issue

Open a GitHub issue matching [.github/ISSUE_TEMPLATE/new-recipe.yml](../../.github/ISSUE_TEMPLATE/new-recipe.yml) with label `new recipe`:

```bash
gh issue create --repo pale-shadow/1337-Noms-The-Hacker-Cookbook \
  --title "[Recipe] <Recipe Title>" \
  --label "new recipe" \
  --body "<rendered form sections: Recipe Title, Author / Handle, Category, ...>"
```

Record the returned `<issue-number>`.

## Step 3: Author the Recipe on a Clean Branch

1. Branch from up-to-date `main`:

   ```bash
   git checkout -b recipe/<slug> main
   ```

2. Author `<CATEGORY>/<handle>_<dish_name>.md` using [.admin/templates/recipe_skel.md](../../.admin/templates/recipe_skel.md).
3. Place any optional photos in `<CATEGORY>/images/` and reference them with relative links.
4. Ensure the file includes valid YAML frontmatter, an `# H1` title, `## Ingredients` (bulleted list), and `## Instructions` (numbered list).

## Step 4: Run Local Validation Gate

Run both the schema/structure validator and `markdownlint` before committing:

```bash
python3 skills/submit-recipe/scripts/validate_submission.py <CATEGORY>/<handle>_<dish_name>.md
npx -y markdownlint-cli -c .github/.markdownlint.json <CATEGORY>/<handle>_<dish_name>.md
```

Fix every reported error before pushing.

## Step 5: Open the Single-Recipe PR

Push the branch and open a PR using [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md), linking `Closes #<issue-number>` and clearly noting human attribution:

```bash
gh pr create --repo pale-shadow/1337-Noms-The-Hacker-Cookbook \
  --base main \
  --head recipe/<slug> \
  --title "Add recipe: <Recipe Title>" \
  --body "## Linked Issue

Closes #<issue-number>

## PR Type

- [x] New Recipe (1 recipe per PR; linked to a **New Recipe** issue)
- [ ] Recipe Update
- [ ] Administrative / Docs / CI / Tooling

## Summary

- Adds \`<CATEGORY>/<handle>_<dish_name>.md\` on behalf of <author>.

## Policy & Quality Checklist

- [x] Linked issue was created using the appropriate issue template (#<issue-number>)
- [x] Scope is clean (one recipe per PR; no \`.admin/\` or \`.github/\` changes)
- [x] Recipe YAML frontmatter conforms to \`.admin/schema/recipe.schema.json\`
- [ ] \`CREDITS.md\` updated (if new contributor)
- [x] \`Lint markdown\` and \`PR Policy & Recipe Validation\` checks pass"
```

Wait for all CI checks (`Lint markdown`, `PR Policy & Recipe Validation`, and `GitGuardian Security Checks`) to pass before requesting review.
