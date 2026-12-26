# Precia Workflow Rules

1. **English Only:** Write all code, comments, docstrings, docs, commit messages, and PRs in English.
2. **No Monoliths:** Keep every module under `src/precia/` focused on a single responsibility (soft cap 250 lines, hard CI limit 350 lines). Split immediately before a file grows large.
3. **Never Manual-Bump Patch:** Let `.github/workflows/version-bump-after-merge.yml` handle `x.y.z+1` automatically after PR merge to `main`.
4. **Verify Before Merge:** Run `python scripts/check_modularity.py` and `pytest` before opening or merging a PR.
5. **Preserve Review Gate:** Always route generated banners through HTML preview (`Left: Original JP | Right: Generated EN`) before applying to `PriconneRe-TL`.
6. **Keep Core Decoupled:** `core/` and `integrations/` must remain independent of CLI/GUI layers so future GUI wrapping requires zero logic duplication.
