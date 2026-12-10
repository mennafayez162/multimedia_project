import cv2
import numpy as np
import matplotlib.pyplot as plt


def _read_bgr(image_path):
    data = np.fromfile(image_path, dtype=np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def rgb_to_cmy(image_path, show_plot=False):
    bgr = _read_bgr(image_path)
    if bgr is None:
        return None

    rgb_norm = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    R, G, B = cv2.split(rgb_norm)

    C = 1.0 - R
    M = 1.0 - G
    Y = 1.0 - B

    cmy_image = (cv2.merge([C, M, Y]) * 255.0).clip(0, 255).astype(np.uint8)
    if show_plot:
        plt.imshow(cmy_image)
        plt.show()
    return cmy_image


def rgb_to_cmyk(image_path, show_plot=False):
    bgr = _read_bgr(image_path)
    if bgr is None:
        return None

    rgb_norm = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    r, g, b = cv2.split(rgb_norm)

    k = 1.0 - np.maximum(np.maximum(r, g), b)
    denom = (1.0 - k) + 1e-10

    c = (1.0 - r - k) / denom
    m = (1.0 - g - k) / denom
    y = (1.0 - b - k) / denom

    cmyk_image = (cv2.merge([c, m, y, k]) * 255.0).clip(0, 255).astype(np.uint8)
    if show_plot:
        plt.imshow(cmyk_image)
        plt.show()
    return cmyk_image


def bgr_to_hsv(image_path, show_plot=False):
    bgr = _read_bgr(image_path)
    if bgr is None:
        return None

    hsv_image = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    if show_plot:
        plt.imshow(hsv_image)
        plt.show()
    return hsv_image
