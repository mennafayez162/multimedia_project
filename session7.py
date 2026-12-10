import cv2
import matplotlib.pyplot as plt
import numpy as np


def quantize_single_bits(image_path, bits=3, show_plot=False):
    data = np.fromfile(image_path, dtype=np.uint8)
    bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if bgr is None:
        return None

    image = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    b = max(1, min(8, int(bits)))
    levels = 2 ** b

    max_val = float(image.max())
    if max_val == 0:
        quantized = np.zeros_like(image, dtype=np.uint8)
    else:
        bins = np.linspace(0, max_val, levels)
        indices = np.clip(np.digitize(image, bins) - 1, 0, len(bins) - 1)
        quantized = bins[indices].clip(0, 255).astype(np.uint8)

    if show_plot:
        plt.imshow(quantized)
        plt.title(f"{b}-bit Quantization")
        plt.show()
    return quantized


def quantize_image(image_path, show_plot=False):
    img1 = quantize_single_bits(image_path, bits=5, show_plot=show_plot)
    img2 = quantize_single_bits(image_path, bits=4, show_plot=show_plot)
    img3 = quantize_single_bits(image_path, bits=3, show_plot=show_plot)
    img4 = quantize_single_bits(image_path, bits=2, show_plot=show_plot)
    return img1, img2, img3, img4
