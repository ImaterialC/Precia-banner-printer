# Precia Banner Printer

**Precia** is an automated banner reconstruction and English localization CLI tool (with future GUI support) for **Princess Connect! Re:Dive (JP)**, built as a dedicated branch of the [PriconneRe-TL](https://github.com/ImaterialC/PriconneRe-TL) fan-translation ecosystem.

## Ecosystem Integration

- **[PriconneRe-TL](https://github.com/ImaterialC/PriconneRe-TL)** — Source of truth for canonical English character names, variants, and voice actor (CV/VA) credits via Canonical Glossary v4 (`docs/glossary/`), and deployment target for approved banner textures (`src/BepInEx/Translation/en/Texture/BannerGacha/` and `Banner/`).
- **[Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)** — Asset & truth-version companion. Precia compares its recorded truth version against Kyouka, triggers truth-version updates proactively, checks whether new banners are already downloaded, resolves character synonyms when banner IDs do not match unit IDs, and downloads candidate source textures for clean reconstruction.
- **[Quria-Texture-Studio](https://github.com/ImaterialC/Quria-Texture-Studio)** — Sibling texture studio sharing repository workflow conventions (automated post-merge patch versioning, modular architecture, and HTML visual QA).

## High-Level Workflow

1. **Truth Version Sync & Discovery** — Compare Precia's local truth version with Kyouka. If an update exists, trigger Kyouka's truth-version refresh and notify the user of newly added banners.
2. **Candidate Resolution & Download** — Match user-provided character names/IDs against the PriconneRe-TL glossary and Kyouka's synonym/alias resolver, then download any missing banner and source textures (`still_unit`, `unit_plate`, etc.).
3. **Clean Reconstruction & Compositing** — Align clean datamine artwork to the original JP banner at sub-pixel precision (preserving pop-out alpha regions), overlay localized EN templates, and render dynamic character/CV typography.
4. **HTML Visual QA** — Generate a side-by-side HTML preview (**Left: Original JP** vs **Right: Generated EN**) for human inspection.
5. **CLI Approval & Deployment** — Once approved, run the CLI apply command to copy finalized PNGs (preserving `[HASH1-HASH2]` filenames) into the local `PriconneRe-TL` texture directory.

## Development Rules

See [`AGENTS.md`](AGENTS.md) and [`.agents/rules/precia-workflow.md`](.agents/rules/precia-workflow.md) for mandatory repository standards, including:

- **English-only codebase and documentation** (code, comments, docstrings, guides, commit messages, and PRs).
- **Strict anti-monolith modularity** (enforced in CI via `scripts/check_modularity.py`).
- **Automated patch versioning (`x.y.z+1`)** after every merged PR to `main`.

## Quick Start

```bash
pip install -e ".[dev]"
precia --version
pytest
python scripts/check_modularity.py
```
