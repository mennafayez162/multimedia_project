import numpy as np
from PIL import Image, ImageDraw, ImageOps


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


def cmyk_preview(cmyk_img, cell=320):
    sheet = Image.new("RGB", (cell * 3, cell * 2 + 40), "white")
    draw = ImageDraw.Draw(sheet)
    names = ("Cyan (C)", "Magenta (M)", "Yellow (Y)", "Black (K)")

    for i, (name, band) in enumerate(zip(names, cmyk_img.split())):
        ink = ImageOps.invert(band)
        ink.thumbnail((cell - 10, cell - 30))
        x = (i % 3) * cell + 5
        y = (i // 3) * (cell + 20) + 22
        draw.text((x, y - 16), name, fill="black")
        sheet.paste(ink.convert("RGB"), (x, y))

    small = cmyk_img.copy()
    small.thumbnail((cell * 2 - 10, cell - 30))
    c, m, y, k = [np.array(band, dtype=np.float32) / 255.0 for band in small.split()]
    rgb = np.stack([255.0 * (1.0 - ch) * (1.0 - k) for ch in (c, m, y)], axis=-1)
    final = Image.fromarray(np.round(rgb).astype(np.uint8))

    x = cell + 5
    y = cell + 20 + 22
    draw.text((x, y - 16), "Final result (RGB rebuilt from CMYK)", fill="black")
    sheet.paste(final, (x, y))
    return sheet
