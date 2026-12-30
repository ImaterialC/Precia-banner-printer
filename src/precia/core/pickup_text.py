"""Render the name and cast line in the wide home-banner coordinate system."""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _lettering(text: str, width: int, height: int) -> Image.Image:
    for face in ("Nunito-Black.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            font = ImageFont.truetype(face, 156)
            break
        except OSError:
            continue
    else:
        raise ValueError("Install Nunito Black, Arial Bold or DejaVu Sans Bold for captions.")
    left, top, right, bottom = font.getbbox(text)
    ink = Image.new("L", (right-left, bottom-top))
    ImageDraw.Draw(ink).text((-left, -top), text, fill=255, font=font)
    return ink.resize((width*4, height*4), Image.Resampling.LANCZOS)


def caption(name: str, actor: str, limited: bool) -> Image.Image:
    mask = Image.new("L", (512*4, 60*4))
    if limited:
        fields = [(name, 23, 37, 105, 38), ("Arrives!", 134, 37, 104, 25),
                  (f"CV: {actor}", 254, 37, 191, 21)]
        colors = ((255, 165, 12), (194, 83, 0))
    else:
        fields = [(f"CV: {actor}", 106, 37, 157, 22), (name, 279, 37, 87, 37),
                  ("Arrives!", 371, 37, 81, 24)]
        colors = ((255, 112, 176), (197, 15, 100))
    for text, x, baseline, width, height in fields:
        ink = _lettering(text, width, height)
        mask.paste(ink, (x*4, (baseline-height+6)*4))
    # Expand at display resolution so the white keyline stays round in game.
    distance = cv2.distanceTransform((np.asarray(mask) < 120).astype("uint8"), cv2.DIST_L2, 5)
    outline = Image.fromarray((np.clip(23 - distance, 0, 1)*255).astype("uint8"))
    layer = Image.new("RGBA", mask.size)
    shadow = Image.new("RGBA", mask.size, (105, 31, 68) if not limited else (115, 47, 2))
    shadow.putalpha(outline.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v*0.8))
    layer.alpha_composite(shadow, (0, 7))
    layer.paste("white", mask=outline)
    ramp = np.linspace(*colors, num=144).astype("uint8")
    gradient = np.pad(ramp, ((32, 64), (0, 0)), mode="edge")
    fill = Image.fromarray(gradient[:, None, :]).resize(mask.size)
    layer.paste(fill.convert("RGBA"), mask=mask)
    result = Image.new("RGBA", (256, 256))
    result.alpha_composite(layer.resize((256, 60), Image.Resampling.LANCZOS), (0, 188))
    return result
