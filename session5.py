import numpy as np
from PIL import Image, ImageDraw

from session4 import to_grayscale


def gray_histogram_counts(img):
    gray = np.array(to_grayscale(img))
    return np.bincount(gray.ravel(), minlength=256)


def histogram_image(img):
    counts = gray_histogram_counts(img)
    left, bottom, height = 30, 370, 320

    canvas = Image.new("RGB", (left + 256 * 3 + 20, 420), "white")
    draw = ImageDraw.Draw(canvas)

    for level, count in enumerate(counts):
        h = int(count / counts.max() * height)
        x = left + level * 3
        draw.rectangle([x, bottom - h, x + 2, bottom], fill=(70, 70, 70))

    draw.line([left, bottom, left + 768, bottom], fill="black", width=2)
    draw.text((left, 10), "Grayscale histogram", fill="black")
    draw.text((left, bottom + 8), "0", fill="black")
    draw.text((left + 374, bottom + 8), "128", fill="black")
    draw.text((left + 751, bottom + 8), "255", fill="black")
    return canvas
