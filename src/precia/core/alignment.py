"""Match the exposed part of a banner to a larger clean illustration."""

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image


@dataclass(frozen=True)
class Alignment:
    artwork: Image.Image
    confidence: float
    scale: float


def align(original: Image.Image, still: Image.Image, visible: tuple[int, int, int, int]) -> Alignment:
    """Search across scales, then refine the crop at subpixel precision."""
    width, height = original.size
    x, y, right, bottom = visible
    patch = np.asarray(original.convert("L"))[y:bottom, x:right]
    if patch.std() < 3:
        raise ValueError("Insufficient artwork detail to align this banner.")
    template = cv2.GaussianBlur(patch, (5, 5), 1.1)
    source = np.asarray(still.convert("L"))
    minimum = max(width / still.width, height / still.height)
    best = -1.0
    for scale in np.geomspace(minimum, minimum * 4, 49):
        size = (round(still.width * scale), round(still.height * scale))
        scaled = cv2.resize(source, size, interpolation=cv2.INTER_AREA)
        # Limit the search to crops that cover the complete banner.
        region = scaled[y:size[1] - height + bottom, x:size[0] - width + right]
        scores = cv2.matchTemplate(cv2.GaussianBlur(region, (5, 5), 1.1),
                                   template, cv2.TM_CCOEFF_NORMED)
        _, score, _, origin = cv2.minMaxLoc(scores)
        if score > best:
            best, offset, matched_size = score, origin, size
    if best < 0.32:
        raise ValueError("No usable artwork match. Check the supplied still and title side.")

    # Refine using only the exposed patch, with the original lettering out of view.
    ox, oy = offset
    resized = cv2.resize(source, matched_size, interpolation=cv2.INTER_AREA)
    initial = np.float32([[1, 0, ox + x], [0, 1, oy + y]])
    transform = initial.copy()
    try:
        _, refined = cv2.findTransformECC(
            patch, resized, initial.copy(), cv2.MOTION_AFFINE,
            (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-6), None, 5,
        )
        if np.linalg.norm(refined[:, :2] - np.eye(2)) < 0.13:
            transform = refined
    except cv2.error:
        # ECC may not converge on compressed images. Score the initial crop below.
        pass
    transform[:, 2] -= transform[:, :2] @ np.float32([x, y])
    corners = np.float32([[5, 5], [width - 6, 5], [5, height - 6], [width - 6, height - 6]])
    mapped = corners @ transform[:, :2].T + transform[:, 2]
    if np.any(mapped < 0) or np.any(mapped >= matched_size):
        raise ValueError("The matched artwork does not cover the banner interior.")

    rgb = cv2.resize(np.asarray(still.convert("RGB")), matched_size, interpolation=cv2.INTER_AREA)
    crop = cv2.warpAffine(rgb, transform, original.size,
                          flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    fitted = cv2.cvtColor(crop[y:bottom, x:right], cv2.COLOR_RGB2GRAY)
    confidence = float(cv2.matchTemplate(fitted, patch, cv2.TM_CCOEFF_NORMED)[0, 0])
    if not np.isfinite(confidence) or confidence < 0.28:
        raise ValueError("Alignment failed. Check the supplied artwork.")
    return Alignment(Image.fromarray(crop), confidence, matched_size[0] / still.width)
