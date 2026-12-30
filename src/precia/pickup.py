"""Local source pairs and review staging for Home Pickup."""

import json
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from .core.pickup_home import render
from .integrations.glossary_loader import pickup_names
from .integrations.retl_deployer import tl_checkout
from .preview.comparison import comparison


@dataclass(frozen=True)
class Pickup:
    filename: str
    still: int
    base_unit: int
    actor_key: str
    limited: bool


# Japanese cast keys transcribed from the two originals. English labels come from TL.
PICKUPS = {
    "10425": Pickup("banner_10425 [C04E2627D9-AD6B82D1B0].png", 142031, 132401,
                    "\u9752\u5c71\u5409\u80fd", True),
    "10427": Pickup("banner_10427 [961B110BE1-96F935B3C5].png", 142131, 102001,
                    "\u65e5\u9ad8\u91cc\u83dc", False),
}


def build_pickup(root: Path, banner_id: str):
    from .build import BuildArtifacts, read_image, stage_paths

    item = PICKUPS[banner_id]
    checkout = tl_checkout(root)
    source = checkout / "src/BepInEx/Translation/en/Texture/Banner/New folder" / item.filename
    name, actor = pickup_names(checkout, item.still - 30, item.base_unit, item.actor_key)
    original = read_image(source)
    still = read_image(root / f"still_unit_{item.still}.png")
    title = read_image(root / "Template" / ("Focus_Limited1.png" if item.limited else "Focus_1.png"))
    clean, generated, score = render(original, still, title, item.limited, name, actor)
    folder, preview, record = stage_paths("pickup-home", banner_id)
    folder.mkdir(parents=True, exist_ok=True)
    png = folder / source.name
    clean.save(folder / "clean.png")
    generated.save(png)
    data = png.read_bytes()
    summary = f"{name} · CV: {actor} · Artwork {item.still} · Alignment inliers {score:.1%}"
    warning = "Low alignment confidence. Check the artwork carefully." if score < 0.50 else None
    html = comparison(source.name, source.read_bytes(), data, title="Home Pickup Gacha",
                      size=original.size, meta_line=summary, warning=warning, wide=True)
    preview.write_bytes(html.encode("utf-8"))
    info = {
        "kind": "pickup-home", "filename": source.name,
        "png": sha256(data).hexdigest(), "preview": sha256(preview.read_bytes()).hexdigest(),
        "name": name, "actor": actor, "still": item.still, "inlier_ratio": score,
        "warning": warning,
    }
    record.write_text(json.dumps(info, indent=2), encoding="utf-8")
    return BuildArtifacts("pickup-home", folder, png, preview, record, summary, warning)
