import cv2
import matplotlib.pyplot as plt
import numpy as np


def _read_color_rgb(image_path):
    data = np.fromfile(image_path, dtype=np.uint8)
    bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if bgr is None:
        return None
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def _read_gray(image_path):
    data = np.fromfile(image_path, dtype=np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)


def to_grayscale(image_path, method="weighted", show_plot=False):
    img_rgb = _read_color_rgb(image_path)
    if img_rgb is None:
        return None

    if method == "average":
        gray = np.mean(img_rgb, axis=2).astype(np.uint8)
    else:
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    if show_plot:
        plt.imshow(gray, cmap="gray")
        plt.show()
    return gray


def to_binary(image_path, thresh=128, max_val=255, show_plot=False):
    gray = _read_gray(image_path)
    if gray is None:
        return None

    if show_plot:
        plt.imshow(gray, cmap="gray")
        plt.title("The GrayScale Image")
        plt.xticks([])
        plt.yticks([])
        plt.show()

    binary_img = cv2.threshold(gray, int(thresh), int(max_val), cv2.THRESH_BINARY)[1]
    if show_plot:
        plt.imshow(binary_img, cmap="gray")
        plt.title("The Binary Image")
        plt.xticks([])
        plt.yticks([])
        plt.show()
    return binary_img


def resize_image(image_path, width=None, height=None, show_plot=False):
    gray = _read_gray(image_path)
    if gray is None:
        return None

    rows, columns = gray.shape
    target_w = max(1, int(width)) if width else max(1, columns // 6)
    target_h = max(1, int(height)) if height else max(1, rows // 5)

    image_resized = cv2.resize(gray, (target_w, target_h), interpolation=cv2.INTER_AREA)
    if show_plot:
        plt.imshow(gray, cmap="gray")
        plt.show()
        plt.imshow(image_resized, cmap="gray")
        plt.show()
    return image_resized


def rotate_image(image_path, angle="90_ccw", show_plot=False):
    img = _read_color_rgb(image_path)
    if img is None:
        return None

    angle_map = {
        "90_ccw": cv2.ROTATE_90_COUNTERCLOCKWISE,
        "90_cw": cv2.ROTATE_90_CLOCKWISE,
        "180": cv2.ROTATE_180,
    }
    code = angle_map.get(angle, cv2.ROTATE_90_COUNTERCLOCKWISE)
    rotated_image = cv2.rotate(img, code)

    if show_plot:
        plt.imshow(img)
        plt.show()
        plt.imshow(rotated_image)
        plt.show()
    return rotated_image


def crop_image(image_path, y1=50, y2=100, x1=200, x2=300, show_plot=False):
    img = _read_color_rgb(image_path)
    if img is None:
        return None

    h, w, _ = img.shape
    y1_c = max(0, min(int(y1), h))
    y2_c = max(0, min(int(y2), h))
    x1_c = max(0, min(int(x1), w))
    x2_c = max(0, min(int(x2), w))

    if y2_c <= y1_c or x2_c <= x1_c:
        return np.empty((0, 0, 3), dtype=np.uint8)

    cropped = img[y1_c:y2_c, x1_c:x2_c]
    if show_plot:
        plt.imshow(img)
        plt.show()
        plt.imshow(cropped)
        plt.show()
    return cropped
