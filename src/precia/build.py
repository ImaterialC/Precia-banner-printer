"""Generate localized banner candidates and review files."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

from .core.prize_gacha import align_prize, compose, reconstruct, title_side
from .core.prize_home_banner import build_home_banner
from .preview.comparison import comparison

ROOT = Path(__file__).resolve().parents[2]
BANNER = ROOT / "gacha_banner_30484 [5E6036A78A-7F37E127BA].png"
STILL = ROOT / "still_unit_129531.png"
OUTPUT = ROOT / "output" / "PrizeGacha"
PNG = OUTPUT / BANNER.name
PREVIEW = OUTPUT / "preview.html"
RECORD = OUTPUT / "review.json"

HOME_BANNER = ROOT / "banner_10426 [BC96EE5895-0FEFE415BC].png"
HOME_OUTPUT = ROOT / "output" / "PrizeGachaHome"
KINDS = ("prize-gacha", "prize-home", "pickup-home")


@dataclass(frozen=True)
class BuildArtifacts:
    kind: str
    output_dir: Path
    png: Path
    preview: Path
    record: Path
    summary: str
    warning: str | None


def read_image(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGBA")


def stage_paths(kind: str, banner_id: str | None = None) -> tuple[Path, Path, Path]:
    if kind == "pickup-home":
        from .pickup import PICKUPS

        if banner_id not in PICKUPS:
            raise ValueError("Select a Home Pickup banner ID.")
        folder = ROOT / "output" / "HomePickup" / banner_id
        return folder, folder / "preview.html", folder / "review.json"
    if kind == "prize-gacha":
        return OUTPUT, PREVIEW, RECORD
    if kind == "prize-home":
        return HOME_OUTPUT, HOME_OUTPUT / "preview.html", HOME_OUTPUT / "review.json"
    raise ValueError(f"Unsupported banner kind: {kind}")


def _clean_stale_candidates(output_dir: Path, keep_name: str) -> None:
    for candidate in output_dir.glob("*.png"):
        if candidate.name not in ("clean.png", keep_name):
            candidate.unlink()


def _build_prize_gacha(side: str | None) -> BuildArtifacts:
    original = read_image(BANNER)
    resolved_side = side or title_side(original)
    fit = align_prize(original, read_image(STILL), resolved_side)
    clean = reconstruct(original, fit, resolved_side)
    templates = ROOT / "Template"
    layers = {
        "decor": read_image(templates / "Prize_Decor_1.png"),
        "badge": read_image(templates / f"Prize_canChose_{2 if resolved_side == 'left' else 1}.png"),
        "title": read_image(templates / "Prize_Text_1.png"),
    }
    generated = compose(clean, resolved_side, layers)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    clean.save(OUTPUT / "clean.png")
    generated.save(PNG)
    data = PNG.read_bytes()
    warning = (
        "Low alignment confidence. Inspect the crop carefully."
        if fit.confidence < 0.75
        else None
    )
    meta = f"Title on the {resolved_side} · Alignment confidence (correlation) {fit.confidence:.3f}"
    html = comparison(
        PNG.name,
        BANNER.read_bytes(),
        data,
        title="PrizeGacha",
        size=original.size,
        meta_line=meta,
        warning=warning,
    )
    PREVIEW.write_bytes(html.encode("utf-8"))
    record = {
        "kind": "prize-gacha",
        "filename": PNG.name,
        "png": sha256(data).hexdigest(),
        "preview": sha256(PREVIEW.read_bytes()).hexdigest(),
        "title_side": resolved_side,
        "correlation": fit.confidence,
        "scale": fit.scale,
    }
    RECORD.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return BuildArtifacts(
        kind="prize-gacha",
        output_dir=OUTPUT,
        png=PNG,
        preview=PREVIEW,
        record=RECORD,
        summary=f"Alignment correlation: {fit.confidence:.3f}",
        warning=warning,
    )


def _build_prize_home(banner_path: Path | None) -> BuildArtifacts:
    source = (banner_path or HOME_BANNER).resolve()
    if not source.is_file():
        raise ValueError(f"Banner file not found: {source}")
    original = read_image(source)
    templates = ROOT / "Template"
    layers = {
        "bubble": read_image(templates / "Prize_canChose_3.png"),
        "title": read_image(templates / "Prize_Text_3.png"),
        "subtitle": read_image(templates / "Prize_Text_2.png"),
    }
    result = build_home_banner(original, layers)
    output_dir, preview, record_path = stage_paths("prize-home")
    output_dir.mkdir(parents=True, exist_ok=True)
    _clean_stale_candidates(output_dir, source.name)
    out_png = output_dir / source.name
    result.clean_background.save(output_dir / "clean.png")
    result.generated.save(out_png)
    data = out_png.read_bytes()
    meta = (
        f"Direct 3-layer overlay + localized JP cleanup · "
        f"Bubble {result.bubble_interior_px} px · "
        f"Inpainted {result.mid_inpaint_px + result.bot_inpaint_px} px · Alpha preserved"
    )
    html = comparison(
        source.name,
        source.read_bytes(),
        data,
        title="PrizeGacha Home Banner",
        size=original.size,
        meta_line=meta,
        warning=result.warning,
    )
    preview.write_bytes(html.encode("utf-8"))
    record = {
        "kind": "prize-home",
        "filename": source.name,
        "png": sha256(data).hexdigest(),
        "preview": sha256(preview.read_bytes()).hexdigest(),
        "bubble_interior_px": result.bubble_interior_px,
        "mid_inpaint_px": result.mid_inpaint_px,
        "bot_inpaint_px": result.bot_inpaint_px,
        "warning": result.warning,
    }
    record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return BuildArtifacts(
        kind="prize-home",
        output_dir=output_dir,
        png=out_png,
        preview=preview,
        record=record_path,
        summary=meta,
        warning=result.warning,
    )


def build(
    kind: str = "prize-gacha",
    side: str | None = None,
    banner_path: Path | None = None,
    banner_id: str | None = None,
) -> BuildArtifacts:
    if kind == "pickup-home":
        from .pickup import build_pickup

        if side or banner_path or not banner_id:
            raise ValueError("Home Pickup requires a banner ID and uses its own source and layout.")
        return build_pickup(ROOT, banner_id)
    if kind == "prize-gacha":
        if banner_path is not None:
            raise ValueError("--banner is only supported with --kind prize-home.")
        return _build_prize_gacha(side)
    if kind == "prize-home":
        if side is not None:
            raise ValueError("--title-side is not supported with --kind prize-home.")
        return _build_prize_home(banner_path)
    raise ValueError(f"Unsupported banner kind: {kind}")
