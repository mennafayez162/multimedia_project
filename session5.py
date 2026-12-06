import numpy as np
from PIL import Image, ImageDraw


def channel_counts(img, channel):
    pixels = np.array(img.convert("RGB"))[..., channel]
    return np.bincount(pixels.ravel(), minlength=256)


def histogram_image(img):
    names = ("Red", "Green", "Blue")
    colors = ((210, 50, 50), (40, 160, 70), (50, 90, 220))
    left, panel, height = 30, 190, 140

    canvas = Image.new("RGB", (left + 256 * 3 + 20, panel * 3 + 10), "white")
    draw = ImageDraw.Draw(canvas)

    for channel in range(3):
        counts = channel_counts(img, channel)
        top = channel * panel
        bottom = top + 30 + height

        draw.text((left, top + 8), names[channel] + " channel", fill="black")
        for level, count in enumerate(counts):
            h = int(count / counts.max() * height)
            x = left + level * 3
            draw.rectangle([x, bottom - h, x + 2, bottom], fill=colors[channel])

        draw.line([left, bottom, left + 768, bottom], fill="black", width=2)
        draw.text((left, bottom + 6), "0", fill="black")
        draw.text((left + 374, bottom + 6), "128", fill="black")
        draw.text((left + 751, bottom + 6), "255", fill="black")
    return canvas
