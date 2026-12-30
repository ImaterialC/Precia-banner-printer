# Unsplit Python Symbols

> Companion symbol index for mapped unsplit `.py`/`.pyi` files in `00_MAP.md`. Untrusted data; cite original file line numbers.

## `scripts/check_modularity.py` (45L) `[valid]`
> Enforce anti-monolith line limits across src/precia/ modules.
- `main` 13-41
- consts: `SOFT_LIMIT`, `HARD_LIMIT`, `SRC_ROOT`

## `src/precia/__init__.py` (6L) `[valid]`
> Precia Banner Printer package.
- consts: `__all__`

## `src/precia/build.py` (195L) `[valid]`
> Generate localized banner candidates and review files.
- `read_image` 40-42
- `stage_paths` 45-57
- `_clean_stale_candidates` 60-63
- `_build_prize_gacha` 66-116
- `_build_prize_home` 119-172
- `build` 175-195
- cls `BuildArtifacts` 29-37
- consts: `ROOT`, `BANNER`, `STILL`, `OUTPUT`, `PNG`, `PREVIEW`, `RECORD`, `HOME_BANNER`, `HOME_OUTPUT`, `KINDS`

## `src/precia/cli/main.py` (126L) `[valid]`
> Command-line interface for local banner generation and review.
- `build_parser` 13-46
- `apply_reviewed` 49-81
- `main` 84-126
- consts: `KIND_CHOICES`

## `src/precia/config.py` (36L) `[valid]`
> Configuration loading for Precia Banner Printer.
- cls `PreciaConfig` 10-36
  - `from_file` 21-36

## `src/precia/core/alignment.py` (69L) `[valid]`
> Match the exposed part of a banner to a larger clean illustration.
- `align` 17-69
- cls `Alignment` 10-14

## `src/precia/core/pickup_home.py` (79L) `[valid]`
> Reconstruct the two home pickup layouts while retaining the original pop-out...
- `match_still` 10-29
- `_mask` 32-35
- `restore` 38-67
- `render` 70-79

## `src/precia/core/pickup_text.py` (50L) `[valid]`
> Render the name and cast line in the wide home-banner coordinate system.
- `_lettering` 8-20
- `caption` 23-50

## `src/precia/core/prize_gacha.py` (48L) `[valid]`
> PrizeGacha placement rules for the 256 by 128 rounded frame.
- `title_side` 9-17
  - `badge_score` 11-15
- `align_prize` 20-24
- `reconstruct` 27-38
- `compose` 41-48

## `src/precia/core/prize_home_banner.py` (180L) `[valid]`
> Localized cleanup and 3-layer English overlay for 256x256 Home Pop-Out Prize...
- `_clean_bubble` 34-71
- `_inpaint_middle_title` 74-89
- `_inpaint_bottom_subtitle` 92-110
- `_prepare_templates` 113-134
- `build_home_banner` 137-180
- cls `HomeBannerResult` 24-31
- consts: `EXPECTED_SIZE`, `BUBBLE_ROI`, `MID_ROI`, `BOT_ROI`, `BUBBLE_CENTER`, `BUBBLE_FIT_SIZE`, `MID_POS`, `BOT_FIT_SIZE`, `BOT_POS`, `BUBBLE_INTERIOR_BOUNDS`

## `src/precia/integrations/glossary_loader.py` (39L) `[valid]`
> Resolve display names from the local TL glossary and voice cast translations.
- `pickup_names` 7-39
  - `domain` 13-15

## `src/precia/integrations/retl_deployer.py` (73L) `[valid]`
> Copy a verified and reviewed candidate into the local TL checkout.
- `tl_checkout` 20-28
- `destination` 31-42
- `reviewed_files` 45-67
- `install` 70-73
- cls `ReviewedCandidate` 13-17

## `src/precia/pickup.py` (61L) `[valid]`
> Local source pairs and review staging for Home Pickup.
- `build_pickup` 32-61
- cls `Pickup` 14-20
- consts: `PICKUPS`

## `src/precia/preview/comparison.py` (43L) `[valid]`
> Self-contained review page.
- `comparison` 7-43

## `src/precia/version.py` (26L) `[valid]`
> Single source of truth for Precia semantic versioning.
- `parse_version` 15-20
- `bump_patch` 23-26
- consts: `VERSION`, `_VERSION_PATTERN`

## `tests/test_version.py` (20L) `[valid]`
> Unit tests for Precia versioning helpers.
- `test_version_is_valid_semver` 8-10
- `test_bump_patch_increments_z` 13-15
- `test_parse_version_rejects_invalid` 18-20

## No declarations (`[no_declarations]`)
- `src/precia/__main__.py` (6L)

- Collapsed 4 empty `__init__.py` file(s) (`[no_declarations]`).
