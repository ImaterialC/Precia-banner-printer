"""PrizeGacha placement rules for the 256 by 128 rounded frame."""

import numpy as np
from PIL import Image

from .alignment import Alignment, align


def title_side(original: Image.Image) -> str:
    """Locate the white, gold-edged badge above the title."""
    def badge_score(x: int) -> float:
        region = np.asarray(original.crop((x, 7, x + 49, 41)).convert("RGB"), dtype=float)
        r, g, b = region.transpose(2, 0, 1)
        gold = (r > 155) & (r - b > 82) & (g > b + 20)
        return float(gold.mean() * 3 + (region.min(axis=2) > 238).mean())

    return "left" if badge_score(7) >= badge_score(200) else "right"


def align_prize(original: Image.Image, still: Image.Image, side: str) -> Alignment:
    if original.size != (256, 128):
        raise ValueError("PrizeGacha requires a 256 x 128 banner.")
    visible = (167, 10, 242, 117) if side == "left" else (14, 10, 89, 117)
    return align(original, still, visible)


def reconstruct(original: Image.Image, fit: Alignment, side: str) -> Image.Image:
    """Keep the original outside the title area, including frame and alpha."""
    y, x = np.indices((128, 256), dtype=float)
    if side == "right":
        x = 255 - x
    distance = np.hypot(np.maximum(23.5 - x, 0), np.maximum(abs(y - 63.5) - 40, 0))
    frame = np.clip(19.3 - distance, 0, 1)
    fade = np.clip((174 - x) / 10, 0, 1)
    mask = Image.fromarray(np.rint(255 * frame * fade).astype("uint8"))
    result = Image.composite(fit.artwork.convert("RGBA"), original, mask)
    result.putalpha(original.getchannel("A"))
    return result


def compose(clean: Image.Image, side: str, layers: dict[str, Image.Image]) -> Image.Image:
    result = clean.copy()
    left = side == "left"
    result.alpha_composite(layers["decor"], (10 if left else 71, 67))
    result.alpha_composite(layers["badge"], (1 if left else 191, 4))
    result.alpha_composite(layers["title"], (37 if left else 103, 37))
    result.putalpha(clean.getchannel("A"))
    return result
