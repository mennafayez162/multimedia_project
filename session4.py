import numpy as np
from PIL import Image


def to_grayscale(img):
    rgb = np.array(img.convert("RGB"), dtype=np.float32)
    gray = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    return Image.fromarray(np.round(gray).astype(np.uint8))


def to_binary(img, threshold=127):
    gray = np.array(to_grayscale(img))
    binary = np.where(gray > threshold, 255, 0).astype(np.uint8)
    return Image.fromarray(binary)


def resize_image(img, width, height):
    return img.convert("RGB").resize((width, height), Image.Resampling.BILINEAR)


def rotate_image(img, angle):
    k = {"90 clockwise": -1, "180": 2, "90 counter-clockwise": 1}[angle]
    rotated = np.rot90(np.array(img.convert("RGB")), k)
    return Image.fromarray(rotated.copy())
