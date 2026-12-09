import numpy as np
from PIL import Image, ImageOps


def to_cmy(img):
    rgb = np.array(img.convert("RGB"), dtype=np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    c = 1.0 - r
    m = 1.0 - g
    y = 1.0 - b

    cmy = np.stack([c, m, y], axis=-1)
    return Image.fromarray(np.round(cmy * 255.0).astype(np.uint8))


def to_cmyk(img):
    rgb = np.array(img.convert("RGB"), dtype=np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    k = 1.0 - np.maximum(np.maximum(r, g), b)

    eps = 1e-10
    c = (1.0 - r - k) / (1.0 - k + eps)
    m = (1.0 - g - k) / (1.0 - k + eps)
    y = (1.0 - b - k) / (1.0 - k + eps)

    bands = [Image.fromarray(np.round(ch * 255.0).astype(np.uint8)) for ch in (c, m, y, k)]
    return Image.merge("CMYK", bands)


def cmyk_display(cmyk_img):
    c, m, y, k = [np.array(band, dtype=np.float32) for band in cmyk_img.split()]
    alpha = (k / 255.0)[..., None]
    rgb = np.stack([c, m, y], axis=-1)
    shown = rgb * alpha + 255.0 * (1.0 - alpha)
    return Image.fromarray(np.round(shown).astype(np.uint8))


def cmyk_stages(img, cmyk_img):
    k = ImageOps.invert(cmyk_img.split()[3]).convert("RGB")
    return [
        ("Original image (RGB)", img.convert("RGB")),
        ("CMY:  C = 1 - R,  M = 1 - G,  Y = 1 - B", to_cmy(img)),
        ("K (Black) = 1 - max(R, G, B)   (darker = more ink)", k),
        ("CMYK:  C = (1 - R - K) / (1 - K), same for M and Y   "
         "(C, M, Y shown as colors, K as transparency)", cmyk_display(cmyk_img)),
    ]
