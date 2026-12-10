import cv2
import numpy as np
import matplotlib.pyplot as plt


def show_histogram(image_path, show_plot=True):
    data = np.fromfile(image_path, dtype=np.uint8)
    bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)

    if bgr is None:
        print("Error: image not found! Check the path.")
        return None

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    hists = []

    for i in range(3):
        h = cv2.calcHist([rgb], [i], None, [256], [0, 256])
        hists.append(h)

    if show_plot:
        plt.figure()
        channels = [
            (rgb[:, :, 0].ravel(), "red", "Red (R)"),
            (rgb[:, :, 1].ravel(), "green", "Green (G)"),
            (rgb[:, :, 2].ravel(), "blue", "Blue (B)"),
        ]
        for pixels, color, label in channels:
            plt.hist(pixels, bins=256, range=(0, 256), color=color, alpha=0.5, label=label)

        plt.title("RGB Histogram (plt.hist)")
        plt.xlabel("Pixel Intensity")
        plt.ylabel("Frequency")
        plt.legend()
        plt.show()

    return hists
