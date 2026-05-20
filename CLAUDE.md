# Awesome Claude Skills — CLAUDE.md

Curated collection of Claude skills and plugins. This file explains the repository layout, conventions, and workflows an AI assistant needs to work effectively here.

---

## Repository Overview

**Awesome Claude Skills** is a community-maintained registry of 1000+ production-ready skills for extending Claude's capabilities across Claude.ai, Claude Code, and other agent frameworks. Skills are self-contained packages that give Claude specialized knowledge, workflows, and tool integrations.

### Top-Level Structure

```
awesome-claude-skills/
├── README.md                  # Main skill catalog (Markdown list of all skills)
├── CONTRIBUTING.md            # Contributor guide — read before adding skills
├── .github/workflows/         # CI: validates PRs and labels ready-to-merge ones
│
├── template-skill/            # Minimal blank-slate skill to copy
├── skill-creator/             # Skill for building other skills (meta)
├── skill-share/               # Skill for creating + sharing skills on Slack
│
├── connect/                   # Composio "connect to any app" skill (SDK-based)
├── connect-apps/              # Plugin version of connect (Claude Code plugin)
├── connect-apps-plugin/       # Claude Code plugin definition for connect-apps
├── composio-skills/           # 800+ auto-generated Composio tool-automation skills
│
├── artifacts-builder/         # Build multi-component HTML artifacts (React + shadcn/ui)
├── brand-guidelines/          # Brand guidelines skill
├── canvas-design/             # Canvas design skill with bundled fonts
├── changelog-generator/
├── competitive-ads-extractor/
├── content-research-writer/
├── developer-growth-analysis/
├── document-skills/           # DOCX, PDF, PPTX, XLSX skill family (with schemas/scripts)
├── domain-name-brainstormer/
├── file-organizer/
├── image-enhancer/
├── internal-comms/            # Internal communications skill (with examples/)
├── invoice-organizer/
├── langsmith-fetch/
├── lead-research-assistant/
├── mcp-builder/               # Full guide for building MCP servers
├── meeting-insights-analyzer/
├── raffle-winner-picker/
├── slack-gif-creator/         # GIF creation skill with Python core library
├── tailored-resume-generator/
├── theme-factory/             # Design themes with PDF showcase
├── twitter-algorithm-optimizer/
├── video-downloader/
└── webapp-testing/            # Browser automation / Playwright skill
```

---

## Skill Anatomy

Every skill is a directory containing a required `SKILL.md` and optional bundled resources.

```
skill-name/
├── SKILL.md            ← required; YAML frontmatter + Markdown instructions
├── LICENSE.txt         ← optional; include if licensing differs from repo default
├── scripts/            ← executable code (Python/Bash); run without loading into context
├── references/         ← documentation Claude loads into context as needed
└── assets/             ← files used in output (fonts, templates, images, boilerplate)
```

### SKILL.md Format

```markdown
---
name: skill-name          # hyphen-case; must match directory name
description: One-sentence description of what this skill does and WHEN to use it.
license: Complete terms in LICENSE.txt   # optional
requires:
  mcp: [rube]             # optional; list required MCP servers
---

# Skill Title

Body: imperative/infinitive form ("To accomplish X, do Y"), not second-person.
```

**Critical fields:**
- `name` — must be hyphen-case, matches directory name
- `description` — determines when Claude triggers the skill; be precise and include the trigger scenario (e.g. "This skill should be used when...")

### Progressive Disclosure Loading

Skills load in three layers to conserve context:

| Layer | When loaded | Size |
|-------|-------------|------|
| `name` + `description` | Always | ~100 words |
| `SKILL.md` body | When skill triggers | < 5 000 words |
| Bundled resources (`scripts/`, `references/`, `assets/`) | As needed by Claude | Unlimited |

Scripts can be executed without being read into context.

---

## composio-skills/ Directory

The `composio-skills/` directory contains **832 auto-generated skills** — one per Composio-supported app. Each follows the same pattern:

```
composio-skills/<app>-automation/
└── SKILL.md
```

Example frontmatter:
```yaml
---
name: -21risk-automation
description: "Automate 21risk tasks via Rube MCP (Composio). Always search tools first for current schemas."
requires:
  mcp: [rube]
---
```

All Composio automation skills require the `rube` MCP server and always call `RUBE_SEARCH_TOOLS` first.

---

## README.md Conventions

The README is the canonical skill catalog. The CI workflow enforces these rules on every PR:

- **Only `README.md` may change** in a skill-listing PR (no other files)
- All edits must be within the `## Skills` … `## Getting Started` window
- New bullets must link to **external URLs** (not `composio.dev` or `anthropic.com`)
- No crypto/web3/blockchain/NFT keywords
- New skills must be inserted in **alphabetical order** within their category

Skill entry format (no emojis, consistent punctuation):
```markdown
- [Skill Name](./skill-name/) - One-sentence description. Inspired by [Person/Source].
```

### Skill Categories

- **Business & Marketing** — lead generation, competitive research, branding
- **Communication & Writing** — emails, newsletters, internal comms
- **Creative & Media** — images, video, GIFs, canvas design
- **Development** — MCP servers, code tools, webapp testing
- **Productivity & Organization** — file management, invoices, research

---

## CI / GitHub Actions

`.github/workflows/label-ready-skill.yml` runs on every PR targeting `master`:

1. Fetches base and head `README.md`
2. Lists changed files — fails if anything other than `README.md` changed
3. Validates all edits are within the Skills section
4. Checks that new bullets link to external URLs and contain no blocked keywords
5. Verifies alphabetical order within each category
6. On success, adds the `ready-to-merge` label

---

## Development Workflows

### Adding a New Skill

1. Create `<skill-name>/SKILL.md` (copy `template-skill/SKILL.md`)
2. Add optional `scripts/`, `references/`, `assets/` directories as needed
3. Add a bullet entry to `README.md` in the correct category and alphabetical position
4. Commit: `git commit -m "Add [Skill Name] skill"`

Use `skill-creator/scripts/init_skill.py` to scaffold a new skill:
```bash
python skill-creator/scripts/init_skill.py <skill-name> --path .
```

### Packaging a Skill for Distribution

```bash
python skill-creator/scripts/package_skill.py <path/to/skill-folder>
```

This validates and then zips the skill. Fix any validation errors before packaging.

### Validating a Skill Quickly

```bash
python skill-creator/scripts/quick_validate.py <path/to/skill-folder>
```

---

## Writing Style for SKILL.md

- **Imperative/infinitive form**: "To accomplish X, do Y" — not "You should do X"
- No emojis in skill content (unless the skill itself produces emoji content)
- Keep `SKILL.md` lean; move detailed reference material to `references/` files
- Information must live in either `SKILL.md` or `references/` — not both

---

## Key Skills to Understand

| Skill | Purpose |
|-------|---------|
| `skill-creator/` | Meta-skill for building new skills; covers the full 6-step creation process |
| `template-skill/` | Blank template for new skills |
| `mcp-builder/` | 4-phase guide (Research → Implement → Review → Evaluate) for building MCP servers |
| `artifacts-builder/` | React + Tailwind + shadcn/ui artifact pipeline (init → develop → bundle → share) |
| `connect/` | Composio SDK integration; uses `ClaudeSDKClient` with MCP URL |
| `connect-apps/` | Claude Code plugin version of `connect`; uses `/plugin install composio-toolrouter` |
| `document-skills/` | DOCX, PDF, PPTX, XLSX — each sub-skill has its own `SKILL.md` and `scripts/` |
| `webapp-testing/` | Playwright-based browser automation for testing web apps |

---

## Branch & Git Conventions

- Default branch: `master`
- Feature branches follow: `add-<skill-name>` for contributor PRs
- Automated/AI branches follow: `claude/<description>-<id>` (e.g. `claude/add-claude-documentation-7dilR`)
- Commit messages: `"Add [Skill Name] skill"` for skill additions
- Never push to `master` directly; open a PR and let CI validate

---

## What NOT to Do

- Do not add emojis to `README.md` skill entries
- Do not link to `composio.dev` or `anthropic.com` in new README bullets (CI will reject)
- Do not add crypto/web3/blockchain/NFT content
- Do not put the same information in both `SKILL.md` and a `references/` file
- Do not make `SKILL.md` body exceed ~5 000 words; use `references/` for large docs
- Do not run MCP servers directly in the main process — they block on stdio (use tmux or the evaluation harness)
