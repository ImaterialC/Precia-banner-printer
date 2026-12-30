"""Localized cleanup and 3-layer English overlay for 256x256 Home Pop-Out Prize Gacha banners."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image

EXPECTED_SIZE = (256, 256)
BUBBLE_ROI = (0, 56, 60, 144)
MID_ROI = (0, 126, 182, 196)
BOT_ROI = (0, 190, 242, 245)

BUBBLE_CENTER = (29, 98)
BUBBLE_FIT_SIZE = (48, 51)
MID_POS = (3, 134)
BOT_FIT_SIZE = (226, 46)
BOT_POS = (6, 195)
BUBBLE_INTERIOR_BOUNDS = (1200, 3500)


@dataclass(frozen=True)
class HomeBannerResult:
    clean_background: Image.Image
    generated: Image.Image
    bubble_interior_px: int
    mid_inpaint_px: int
    bot_inpaint_px: int
    warning: str | None


def _clean_bubble(work: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Locate the speech bubble's yellow ring and clear its cream interior."""
    x0, y0, x1, y1 = BUBBLE_ROI
    roi = work[y0:y1, x0:x1]
    r, g, b, a = (roi[:, :, i].astype(int) for i in range(4))
    ring_px = (a > 128) & (r > 195) & (g > 110) & (b < 90)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
        ring_px.astype(np.uint8), connectivity=8
    )
    if n_labels <= 1:
        raise ValueError("Speech bubble yellow ring not detected in home banner.")
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    ring_mask = (labels == largest).astype(np.uint8) * 255
    ring_closed = cv2.morphologyEx(ring_mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))

    filled = ring_closed.copy()
    cv2.floodFill(filled, np.zeros((filled.shape[0] + 2, filled.shape[1] + 2), np.uint8), (0, 0), 128)
    interior = filled == 0
    interior_px = int(interior.sum())
    if interior_px == 0:
        raise ValueError("Speech bubble interior could not be isolated.")

    cream_rgb = np.median(roi[14:28, 16:40].reshape(-1, 4)[:, :3], axis=0).astype(np.uint8)
    near_interior = cv2.dilate(interior.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    kissing_brown = (a > 128) & (r < 195) & (g < 130) & (b < 95) & ((r - b) > 25)
    clear_mask = interior | (near_interior & kissing_brown)
    roi[clear_mask, :3] = cream_rgb
    work[y0:y1, x0:x1] = roi

    full_interior = np.zeros(EXPECTED_SIZE, dtype=bool)
    full_interior[y0:y1, x0:x1] = clear_mask
    bubble_protect = np.zeros(EXPECTED_SIZE, dtype=bool)
    bub_outer = cv2.dilate(
        ((ring_mask > 0) | interior).astype(np.uint8) * 255,
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)),
    ) > 0
    bubble_protect[y0:y1, x0:x1] = bub_outer
    return full_interior, bubble_protect, cream_rgb, interior_px


def _inpaint_middle_title(work: np.ndarray, bubble_protect: np.ndarray) -> int:
    """Erase the fixed JP middle title while protecting card borders and bubble."""
    x0, y0, x1, y1 = MID_ROI
    roi = work[y0:y1, x0:x1]
    r, g, b, a = (roi[:, :, i].astype(int) for i in range(4))
    brown = (a > 128) & (r < 175) & (g < 125) & (b < 95) & ((r - b) > 25)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    closed = cv2.morphologyEx(brown.astype(np.uint8) * 255, cv2.MORPH_CLOSE, kernel)
    mask = cv2.dilate(closed, kernel)
    mask[:, :5] = 0
    mask[:6, :] = 0
    mask[:14, :11] = 0
    mask[:, 170:] = 0
    mask[bubble_protect[y0:y1, x0:x1]] = 0
    work[y0:y1, x0:x1, :3] = cv2.inpaint(roi[:, :, :3], mask, 6, cv2.INPAINT_TELEA)
    return int((mask > 0).sum())


def _inpaint_bottom_subtitle(work: np.ndarray) -> int:
    """Erase the fixed JP bottom subtitle while protecting card borders."""
    x0, y0, x1, y1 = BOT_ROI
    roi = work[y0:y1, x0:x1]
    r, g, b, a = (roi[:, :, i].astype(int) for i in range(4))
    brown = (a > 128) & (r < 190) & (g < 140) & (b < 95) & ((r - b) > 30)
    yellow = (a > 128) & (r > 200) & (g > 180) & (b < 155) & ((r - b) > 55)
    text = (brown | yellow).astype(np.uint8) * 255
    text[:4, :] = 0
    text[48:, :] = 0
    text[:, :6] = 0
    text[:, 233:] = 0
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.dilate(cv2.morphologyEx(text, cv2.MORPH_CLOSE, kernel), kernel)
    mask[:, :5] = 0
    mask[:, 232:] = 0
    mask[52:, :] = 0
    work[y0:y1, x0:x1, :3] = cv2.inpaint(roi[:, :, :3], mask, 5, cv2.INPAINT_TELEA)
    return int((mask > 0).sum())


def _prepare_templates(
    layers: dict[str, Image.Image], cream_rgb: np.ndarray
) -> tuple[Image.Image, Image.Image, Image.Image]:
    """Clean minor template cutout artifacts in memory and fit target sizes."""
    tb = np.asarray(layers["bubble"].convert("RGBA")).copy()
    tr, tg, tb_ch = (tb[:, :, i].astype(int) for i in range(3))
    yy, xx = np.indices(tb.shape[:2])
    sliver = (yy < 22) & (xx < 24) & (tr > 170) & (tg > 130) & ((tr - tb_ch) > 35)
    corner = (yy > 48) & (xx > 44) & ((tr - tb_ch) > 30)
    tb[sliver | corner] = [cream_rgb[0], cream_rgb[1], cream_rgb[2], 0]
    bubble = Image.fromarray(tb, "RGBA").resize(BUBBLE_FIT_SIZE, Image.Resampling.LANCZOS)

    tm = np.asarray(layers["title"].convert("RGBA")).copy()
    if tm.shape[:2] == (64, 175):
        patch = tm[27:34, 19:22]
        dot = (patch[:, :, 3] > 64) & (patch[:, :, 0] < 170) & (patch[:, :, 1] < 120)
        patch[dot] = [255, 255, 255, 255]
        tm[27:34, 19:22] = patch
    title = Image.fromarray(tm, "RGBA")

    subtitle = layers["subtitle"].convert("RGBA").resize(BOT_FIT_SIZE, Image.Resampling.LANCZOS)
    return bubble, title, subtitle


def build_home_banner(original: Image.Image, layers: dict[str, Image.Image]) -> HomeBannerResult:
    """Clean JP text slots locally and composite the 3 English home-banner sprites."""
    rgba = original.convert("RGBA")
    if rgba.size != EXPECTED_SIZE:
        raise ValueError(f"Home Pop-Out Prize Gacha requires a 256 x 256 banner (got {rgba.size[0]} x {rgba.size[1]}).")

    work = np.asarray(rgba).copy()
    full_interior, bubble_protect, cream_rgb, bubble_px = _clean_bubble(work)
    mid_px = _inpaint_middle_title(work, bubble_protect)
    bot_px = _inpaint_bottom_subtitle(work)

    alpha = rgba.getchannel("A")
    clean_bg = Image.fromarray(work, "RGBA")
    clean_bg.putalpha(alpha)

    bubble, title, subtitle = _prepare_templates(layers, cream_rgb)
    generated = clean_bg.copy()

    bubble_layer = Image.new("RGBA", EXPECTED_SIZE, (0, 0, 0, 0))
    bx = BUBBLE_CENTER[0] - bubble.width // 2
    by = BUBBLE_CENTER[1] - bubble.height // 2
    bubble_layer.alpha_composite(bubble, (bx, by))
    bub_arr = np.asarray(bubble_layer).copy()
    bub_arr[~full_interior, 3] = 0
    generated.alpha_composite(Image.fromarray(bub_arr, "RGBA"))

    generated.alpha_composite(title, MID_POS)
    generated.alpha_composite(subtitle, BOT_POS)
    generated.putalpha(alpha)

    low, high = BUBBLE_INTERIOR_BOUNDS
    warning = (
        f"Unexpected speech bubble area ({bubble_px} px). Inspect the top-left bubble carefully."
        if not (low <= bubble_px <= high)
        else None
    )
    return HomeBannerResult(
        clean_background=clean_bg,
        generated=generated,
        bubble_interior_px=bubble_px,
        mid_inpaint_px=mid_px,
        bot_inpaint_px=bot_px,
        warning=warning,
    )
