"""Reconstruct the two home pickup layouts while retaining the original pop-out and frame."""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .pickup_text import caption


def match_still(original: Image.Image, still: Image.Image) -> tuple[Image.Image, float]:
    # Home textures are packed at half their display width. Fit rotation as well as scale.
    wide = cv2.resize(np.asarray(original.convert("L")), (512, 256))
    alpha = cv2.resize(np.asarray(original.getchannel("A")), (512, 256))
    detector = cv2.SIFT_create(contrastThreshold=0.015)
    dest, d = detector.detectAndCompute(wide, (alpha > 200).astype("uint8"))
    src, s = detector.detectAndCompute(np.asarray(still.convert("L")), None)
    if d is None or s is None or len(s) < 2:
        raise ValueError("Insufficient detail to align the home banner.")
    matches = [m for m, n in cv2.BFMatcher().knnMatch(d, s, k=2) if m.distance < 0.8 * n.distance]
    if len(matches) < 8:
        raise ValueError("No reliable correspondence to the supplied artwork.")
    points = np.float32([src[m.trainIdx].pt for m in matches])
    targets = np.float32([dest[m.queryIdx].pt for m in matches])
    matrix, inliers = cv2.estimateAffine2D(points, targets, ransacReprojThreshold=3)
    if matrix is None or inliers.sum() < 8 or np.linalg.det(matrix[:, :2]) <= 0:
        raise ValueError("Unable to align the supplied artwork.")
    art = cv2.warpAffine(np.asarray(still.convert("RGB")), matrix, (512, 256),
                         flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(art).resize(original.size, Image.Resampling.LANCZOS), float(inliers.mean())


def _mask(points: list[tuple[int, int]]) -> Image.Image:
    layer = Image.new("L", (1024, 1024))
    ImageDraw.Draw(layer).polygon([(4*x, 4*y) for x, y in points], fill=255)
    return layer.resize((256, 256), Image.Resampling.LANCZOS)


def restore(original: Image.Image, art: Image.Image, limited: bool) -> Image.Image:
    # The JP title extends into transparent space. Trace only the obscured silhouette.
    if limited:
        outline = [(39, 105), (42, 102), (52, 99), (70, 96), (84, 92),
                   (97, 85), (105, 79), (108, 64), (117, 68), (124, 72),
                   (129, 75), (126, 71), (119, 64), (118, 59), (169, 58),
                   (169, 120), (39, 120)]
        erase = [(0, 60), (101, 60), (108, 68), (119, 74), (129, 77),
                 (135, 71), (164, 71), (164, 115), (88, 115), (0, 114)]
        bottom = [(8, 205), (24, 185), (70, 185), (80, 193), (225, 193),
                  (227, 239), (10, 239)]
    else:
        outline = [(74, 62), (79, 68), (89, 78), (97, 91), (103, 104),
                   (113, 100), (127, 98), (138, 100), (143, 113), (72, 113)]
        erase = [(76, 65), (251, 60), (251, 111), (76, 111)]
        bottom = [(46, 204), (74, 202), (78, 197), (139, 196), (145, 187),
                  (183, 187), (192, 195), (230, 195), (229, 238), (46, 239)]
    blank = art.convert("RGBA")
    blank.putalpha(_mask(outline))
    clean = Image.composite(blank, original, _mask(erase).filter(ImageFilter.GaussianBlur(0.65)))
    # Blend outward into the original star glow, keeping the card border untouched.
    distance = cv2.distanceTransform((np.asarray(_mask(bottom)) < 128).astype("uint8"),
                                     cv2.DIST_L2, 5)
    y, x = np.indices(distance.shape)
    corner = np.hypot(np.maximum(abs(x - 118) - 100, 0), np.maximum(y - 220, 0) * 0.55)
    margin = np.minimum(242 - y, 14 - corner)
    fade = np.minimum((margin / 2).clip(0, 1), (1 - distance / 12).clip(0, 1))
    mask = Image.fromarray(np.uint8(255 * fade))
    clean.paste(art.convert("RGBA"), mask=mask)
    return clean


def render(original: Image.Image, still: Image.Image, title: Image.Image, limited: bool,
           name: str, actor: str) -> tuple[Image.Image, Image.Image, float]:
    if original.size != (256, 256):
        raise ValueError("Home Pickup requires a 256 x 256 banner.")
    art, score = match_still(original, still)
    clean = restore(original, art, limited)
    generated = clean.copy()
    generated.alpha_composite(title, (7, 62) if limited else (77, 66))
    generated.alpha_composite(caption(name, actor, limited))
    return clean, generated, score
