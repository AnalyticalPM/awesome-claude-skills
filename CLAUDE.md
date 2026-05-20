# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repository Is

A curated collection of Claude Skills — reusable instruction packages (`.md` files with optional scripts, references, and assets) that extend AI agents across Claude.ai, Claude Code, the Anthropic API, and other platforms like Cursor and Gemini CLI. Most skills are documentation-only; a few include Python scripts for complex operations.

## Commands

### Running Tests

```bash
# Run all tests with coverage
pytest --cov --cov-report=term-missing -v

# Run a specific test file
pytest slack-gif-creator/tests/test_easing.py -v

# Run a single test by name
pytest slack-gif-creator/tests/test_validators.py::TestValidateDimensions::test_128x128_emoji_is_optimal -v

# Run tests for one subproject
pytest skill-creator/tests/ -v
```

Dependencies: `pip install pytest pytest-cov pillow`

### Skill Creator Scripts

```bash
# Initialize a new skill scaffold
python skill-creator/scripts/init_skill.py <skill-name> --path <destination>

# Validate a skill's frontmatter and structure
python skill-creator/scripts/quick_validate.py <skill-directory>

# Package a skill into a distributable zip (runs validation first)
python skill-creator/scripts/package_skill.py <skill-path> [output-dir]
```

## Skill Format

Every skill is a directory containing a `SKILL.md` with required YAML frontmatter:

```markdown
---
name: my-skill-name          # hyphen-case: lowercase letters, digits, hyphens only; no consecutive or leading/trailing hyphens
description: One-sentence explanation of when to use this skill.
---

# Skill Title
...
```

The `name` field drives validation and naming conventions throughout — `quick_validate.py` enforces the hyphen-case rule and rejects angle brackets in `description`.

Skills may also include:
- `scripts/` — Python (or JS) utilities meant to be run by the agent
- `references/` — Markdown docs loaded into context on demand
- `assets/` — Templates, fonts, or binary files used in output (not loaded into context)

## Architecture of Complex Skills

### `document-skills/`

Four self-contained sub-skills (`docx/`, `xlsx/`, `pptx/`, `pdf/`), each with its own `SKILL.md`, `scripts/`, and `references/`. The PDF sub-skill has the most code: scripts are short, single-purpose utilities (e.g., `check_fillable_fields.py` reads one PDF and prints a message; `fill_pdf_form_with_annotations.py` overlays annotations). Tests live co-located in `pdf/scripts/`.

### `slack-gif-creator/`

A full Python toolkit structured as:
- `core/` — Business logic: `gif_builder.py`, `frame_composer.py`, `visual_effects.py`, `easing.py` (pure math, all functions t→t), `color_palettes.py` (pure transforms), `typography.py`, `validators.py` (Slack size/dimension rules)
- `templates/` — Animation primitives (one file per effect: `bounce.py`, `spin.py`, `shake.py`, etc.) that produce frame sequences consumed by `gif_builder`
- `tests/` — pytest suite covering `easing`, `color_palettes`, and `validators`

### `skill-creator/`

A meta-skill whose `scripts/` contain the tooling for authoring new skills (`init_skill.py`, `package_skill.py`, `quick_validate.py`). Tests live in `skill-creator/tests/`.

## CI

`.github/workflows/tests.yml` — runs `pytest` with coverage on Python 3.11 for pushes to `main` and `claude/*` branches and on all PRs.

`.github/workflows/label-ready-skill.yml` — validates PR submissions: only `README.md` may be changed, skills must be listed alphabetically within their category, URLs must be external HTTPS, and crypto/NFT keywords are blocked. Auto-labels `ready-to-merge` on success.

## Adding a New Skill to the Repository Index

Skills are listed in `README.md` under category headers as alphabetically ordered bullet points:
```
- [Skill Name](skill-directory/) - One-line description.
```
The CI workflow enforces alphabetical order and will reject a PR if the new entry is out of sequence.
