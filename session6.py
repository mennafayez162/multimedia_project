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
    sheet = Image.new("RGB", (cell * 2, cell * 2 + 40), "white")
    draw = ImageDraw.Draw(sheet)
    names = ("Cyan (C)", "Magenta (M)", "Yellow (Y)", "Black (K)")

    for i, (name, band) in enumerate(zip(names, cmyk_img.split())):
        ink = ImageOps.invert(band)
        ink.thumbnail((cell - 10, cell - 30))
        x = (i % 2) * cell + 5
        y = (i // 2) * (cell + 20) + 22
        draw.text((x, y - 16), name, fill="black")
        sheet.paste(ink.convert("RGB"), (x, y))
    return sheet
