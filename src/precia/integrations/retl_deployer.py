"""Copy a verified and reviewed candidate into the local TL checkout."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from ..config import PreciaConfig


@dataclass(frozen=True)
class ReviewedCandidate:
    filename: str
    data: bytes
    warning: str | None


def tl_checkout(root: Path) -> Path:
    config_path = root / "config.json"
    if not config_path.is_file():
        raise ValueError("Set paths.priconnere_tl_root in config.json.")
    config = PreciaConfig.from_file(config_path)
    checkout = config.priconnere_tl_root.expanduser()
    if not checkout.is_absolute():
        checkout = config_path.parent / checkout
    return checkout.resolve()


def destination(root: Path, name: str, kind: str = "prize-gacha") -> Path:
    checkout = tl_checkout(root)
    config = PreciaConfig.from_file(root / "config.json")
    subdir = Path(config.gacha_banner_subdir)
    if subdir != Path("src/BepInEx/Translation/en/Texture/BannerGacha"):
        raise ValueError("Set deployment.gacha_banner_subdir to the BannerGacha path in config.example.json.")
    parent = checkout.resolve() / subdir
    if not parent.is_dir():
        raise ValueError(f"Missing BannerGacha directory: {parent}")
    if kind == "pickup-home":
        return parent / name
    return parent / "PrizeGacha" / name


def reviewed_files(
    output_dir: Path,
    preview: Path,
    record: Path,
    fallback_name: str | None = None,
) -> ReviewedCandidate:
    info = json.loads(record.read_text(encoding="utf-8"))
    filename = str(info.get("filename") or fallback_name or "")
    if not filename or Path(filename).name != filename or filename in (".", ".."):
        raise ValueError("Invalid target filename in review.json. Build again.")
    png = output_dir / filename
    data = png.read_bytes()
    if (
        sha256(data).hexdigest() != info["png"]
        or sha256(preview.read_bytes()).hexdigest() != info["preview"]
    ):
        raise ValueError("The candidate or preview changed. Build and review again.")
    warning = info.get("warning") or None
    if warning is None and "correlation" in info:
        score = float(info["correlation"])
        if score < 0.75:
            warning = f"Low alignment confidence ({score:.3f}). Check the crop carefully."
    return ReviewedCandidate(filename=filename, data=data, warning=warning)


def install(target: Path, approved: bytes) -> None:
    target.parent.mkdir(exist_ok=True)
    with target.open("xb") as output:
        output.write(approved)
