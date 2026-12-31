# Contributing to 1337 Noms: The Hacker Cookbook

Welcome! This is a community-compiled collection of recipes from around the hacker community.

By submitting a recipe, you retain copyright in your original work and release it under [CC BY-ND 4.0](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/LICENSE), while granting project maintainers and contributors permission to format, lint, add metadata, submit errata PRs across GitHub forks, and publish your recipe in compiled PDF and web editions of the cookbook. First-party code, scripts, schemas, and CI workflows are licensed under the [MIT License](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/LICENSES/MIT.txt) (see [REUSE.toml](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/REUSE.toml)). Any proceeds from printed editions go to a charitable cause chosen by the maintainers.

## Submission Policy (Issue-First)

- **Every PR must link to an issue** (`Closes #<number>` or `Relates to #<number>`) created with the matching GitHub Issue Template.
- **One recipe per PR.** Do not bundle multiple new recipes into a single PR, and keep recipe submissions separate from `.admin/` or `.github/` administrative changes.

## Which Path? (30 Seconds)

### Option 1: New to GitHub — Open a Recipe Issue

1. Open the [New Issue chooser](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/issues/new/choose).
2. Click **Get Started** next to **New Recipe**.
3. Fill in the form fields (title, handle/name, category, times, ingredients, and numbered instructions).
4. Submit the issue. Maintainers or automation will convert it into a Markdown recipe PR.

### Option 2: Comfortable with Git — Issue + Pull Request

1. Open a **New Recipe** issue using the [New Issue chooser](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/issues/new/choose) first and note the issue number.
2. Fork and clone [pale-shadow/1337-Noms-The-Hacker-Cookbook](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook), then create a branch for your single recipe.
3. Copy [.admin/templates/recipe_skel.md](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/.admin/templates/recipe_skel.md) into the matching category folder (`APPETIZERS/`, `BREAKFAST/`, `COOKWARE/`, `DESSERTS/`, `DRINKS/`, `ENTREES/`, `SAUCES/`, `SIDES/`, or `SNACKS/`) using `<handle>_<dish_name>.md`.
4. Add any optional photos to that category's `images/` directory and add yourself to [CREDITS.md](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/CREDITS.md).
5. Open a Pull Request against `main` using the PR template, include `Closes #<issue-number>`, and ensure all CI checks (`Lint markdown` and `PR Policy & Recipe Validation`) pass.

## Recipe Format

Every recipe is a Markdown (`.md`) file with YAML frontmatter at the top:

```yaml
---
title: "Your Dish Name"
author: "@yourhandle"
date: "YYYY-MM-DD"
prep_time: 15
cook_time: 30
yield: "4 servings"
difficulty: "low"
tags:
  - tag-one
hardware:
  - skillet
---
```

- `title`: Recipe name (required).
- `author`: Your handle or name for attribution (required).
- `date`: Submission date in `YYYY-MM-DD` format (required).
- `prep_time` / `cook_time`: Whole minutes (`integer >= 0`).
- `yield`: Servings or output quantity (e.g., `"2 large bowls"`).
- `difficulty`: One of `"low"`, `"medium"`, or `"high"`.
- `tags`: Short keywords for search and indexing.
- `hardware`: Key kitchen gear needed (blender, Dutch oven, smoker, etc.).

Below the frontmatter, include:

- An `# H1` title and optional short intro/story.
- `## Ingredients` as a bulleted list (include Metric and Imperial units when convenient).
- `## Instructions` as a numbered list (`1.`, `2.`, `3.`).
- Optional `## Tips` or drink pairings.

## Machine-Readable Schema & Agent Skill

The formal validation contract for recipe frontmatter lives at [.admin/schema/recipe.schema.json](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/.admin/schema/recipe.schema.json). Contributors, CI, and automation tooling (including `.admin/src/populate_frontmatter.py`) target this schema.

AI agents submitting recipes on behalf of humans should follow the portable skill at [skills/submit-recipe/SKILL.md](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/skills/submit-recipe/SKILL.md) and run `skills/submit-recipe/scripts/validate_submission.py` before opening a PR.

## Maintainers

- `@theDevilsVoice` (`devsecfranklin`)
- `@iHeartMalware`
