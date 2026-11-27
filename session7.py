import numpy as np
from PIL import Image


def quantize_image(img, bits):
    image = np.array(img.convert("RGB"))

    bins = np.linspace(0, image.max(), 2 ** bits)
    digitized = np.digitize(image, bins)
    quantized = bins[digitized - 1].astype(int)

    return Image.fromarray(quantized.astype(np.uint8))
