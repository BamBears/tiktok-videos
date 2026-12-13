"""'Shader pack' look for the blocky stories (Sam, Dec 13 2026: brighter + shaders).
Applied to each rendered frame before captions: lift, vivid color, bloom, sun rays, soft far blur, vignette."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

_CACHE = {}


def _maps(h, w):
    if (h, w) not in _CACHE:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        sx, sy = -0.08 * w, -0.06 * h                        # sun just outside the top-left corner
        ang = np.arctan2(y - sy, x - sx)
        dist = np.hypot(x - sx, y - sy) / np.hypot(w, h)
        rays = np.clip(np.sin(ang * 23) * 0.6 + np.sin(ang * 41 + 1.7) * 0.4, 0, 1)
        rays = gaussian_filter(rays * np.exp(-dist * 2.6), 3)
        sun = np.exp(-(dist / 0.30) ** 2)
        vig = 1 - 0.16 * np.clip((((x / w - 0.5) / 0.75) ** 2 + ((y / h - 0.5) / 0.72) ** 2), 0, 1)
        far = np.clip((0.34 - y / h) / 0.34, 0, 1)           # only the top third softens
        _CACHE[(h, w)] = (rays[..., None], sun[..., None], vig[..., None], far[..., None])
    return _CACHE[(h, w)]


def shade(im):
    """PIL RGB image -> PIL RGB image."""
    a = np.asarray(im.convert('RGB'), np.float32) / 255
    h, w = a.shape[:2]
    rays, sun, vig, far = _maps(h, w)
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    day = float(np.clip((lum.mean() - 0.32) / 0.22, 0, 1))   # 0 = storm / night, 1 = sunny
    # soft depth of field on the far background
    soft = gaussian_filter(a, (1.6, 1.6, 0))
    a = a * (1 - far) + soft * far
    # brighter: lift midtones, then a gentle S curve for punch
    a = np.clip(a * (1.07 + 0.05 * (1 - day)), 0, 1) ** (0.83 - 0.09 * (1 - day))
    a = a + 0.38 * (a * a * (3 - 2 * a) - a)
    a = a + 0.07 * (1 - a) ** 3 * np.clip(a * 6, 0, 1)        # lift the shadows a little
    # vivid color
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = np.clip(lum + (a - lum) * 1.38, 0, 1)
    # warm highlights, cool shadows
    a = a + day * lum ** 2 * np.array([0.045, 0.015, -0.045], np.float32) + (1 - lum) ** 2 * np.array([-0.02, 0.0, 0.035], np.float32)
    a = np.clip(a, 0, 1)
    # bloom
    hi = np.clip(a - 0.68, 0, 1) * 2.2
    small = hi[::4, ::4]
    glow = np.asarray(Image.fromarray((np.clip(gaussian_filter(small, (5, 5, 0)) + gaussian_filter(small, (14, 14, 0)), 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255
    a = 1 - (1 - a) * (1 - glow * 0.42)
    # sun glow and light rays
    light = (sun * 0.30 + rays * 0.20) * day
    a = 1 - (1 - a) * (1 - light * np.array([1.0, 0.86, 0.55], np.float32))
    # crisp edges + vignette
    sharp = a - gaussian_filter(a, (1.0, 1.0, 0))
    a = np.clip((a + sharp * 0.45 * (1 - far)) * vig, 0, 1)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8))
