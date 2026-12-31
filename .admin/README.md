# Admin & Build Tooling

Maintenance scripts, schemas, templates, and LaTeX publication assets for **1337 Noms: The Hacker Cookbook**.

## Directory Map

| Path | Purpose |
| --- | --- |
| `bin/` | Shell helpers (`generate_book.sh`, `formatting.sh`) |
| `docs/` | Architecture and engineering proposals (see [repo-layout-and-python-testing.md](docs/repo-layout-and-python-testing.md)) |
| `latex/` | LaTeX preamble, frontmatter, mainmatter, and backmatter sources |
| `schema/` | Machine-readable frontmatter contract (`recipe.schema.json`) |
| `src/` | Python utilities (`generate_bom.py`, `populate_frontmatter.py`, `requirements.txt`) |
| `templates/` | Canonical recipe Markdown starter (`recipe_skel.md`) |

## Prerequisites

- [Git Large File Storage (LFS)](https://git-lfs.com/) for large book assets
- Autotools (`autoconf >= 2.72`, `automake`, `m4`) for `Makefile.am` workflows
- Python 3 with virtual environments (activate using POSIX `.`, not `source`)

### OpenBSD

```sh
doas pkg_add git-lfs latexmk dos2unix
```

Configure `TEXMFHOME` so TeX Live resolves local style files under `.admin/latex/`.

## Common Tasks

### Generate the PDF Book

Run the LaTeX build wrapper from the repository root or `.admin/`:

```sh
.admin/bin/generate_book.sh
```

### Python Environment & Utilities

```sh
python3 -m venv /tmp/venv
. /tmp/venv/bin/activate
python -m pip install -r .admin/src/requirements.txt
```

- **Validate a recipe:** `python3 skills/submit-recipe/scripts/validate_submission.py <CATEGORY>/<recipe>.md`
- **Generate Bill of Materials:** `python3 .admin/src/generate_bom.py -b . -o BOM.md`
- **Populate YAML frontmatter (requires `GEMINI_API_KEY`):** `python3 .admin/src/populate_frontmatter.py -d .`

## Planning Docs

- [Repository Layout & Python Test Coverage Plan](docs/repo-layout-and-python-testing.md)
