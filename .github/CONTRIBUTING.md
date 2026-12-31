# Contributing to 1337 Noms: The Hacker Cookbook

Welcome! This is a community-compiled collection of recipes from around the hacker community.

By submitting a recipe, you release it under the repository's [LICENSE](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/LICENSE) (CC BY-ND 4.0). Any proceeds from printed editions go to a charitable cause chosen by the maintainers.

## Which Path? (30 Seconds)

### Option 1: New to GitHub — Open a Recipe Issue

1. Open the [Issues tab](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/issues/new/choose).
2. Click **Get Started** next to **New Recipe**.
3. Fill in the form fields (title, handle/name, category, times, ingredients, and numbered instructions).
4. Submit the issue. Maintainers or automation will convert it into a Markdown recipe file.

### Option 2: Comfortable with Git — Open a Pull Request

1. Fork and clone [pale-shadow/1337-Noms-The-Hacker-Cookbook](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook), then create a feature branch.
2. Copy [.admin/templates/recipe_skel.md](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/.admin/templates/recipe_skel.md) into the matching category folder (`APPETIZERS/`, `BREAKFAST/`, `COOKWARE/`, `DESSERTS/`, `DRINKS/`, `ENTREES/`, `SAUCES/`, `SIDES/`, or `SNACKS/`) using `<handle>_<dish_name>.md`.
3. Add any optional photos to that category's `images/` directory and link them from your recipe.
4. Add yourself to [CREDITS.md](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/CREDITS.md).
5. Open a Pull Request against `main` and make sure the `Lint markdown` check passes.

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

## Machine-Readable Schema

The formal validation contract for recipe frontmatter lives at [.admin/schema/recipe.schema.json](https://github.com/pale-shadow/1337-Noms-The-Hacker-Cookbook/blob/main/.admin/schema/recipe.schema.json). Contributors and automation tooling (including `.admin/src/populate_frontmatter.py`) target this schema.

## Maintainers

- `@theDevilsVoice` (`devsecfranklin`)
- `@iHeartMalware`
