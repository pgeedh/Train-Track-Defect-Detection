"""Locate both rails in footage from a forward-facing train camera."""
import argparse
from math import comb

import cv2
import numpy as np

# Compares each pixel with its horizontal neighbourhood, to pick out narrow lines.
LINE_FILTER = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))

# Sliding-window search, in pixels of the cropped frame.
LEFT_WINDOW = (20, 190)
RIGHT_WINDOW = (200, 370)
MAX_X = 390
ROWS = range(340, 40, -15)  # bottom to top
ROW_HEIGHT = 15
WINDOW_WIDTH = 60

CURVE_SAMPLES = 50
HISTORY_WEIGHT = 0.5

GREEN, RED, BLUE, WHITE = (0, 255, 0), (0, 0, 255), (255, 0, 0), (255, 255, 255)


class RailTracker:
    """Finds the rails frame by frame, smoothing each frame with its history."""

    def __init__(self, left=450, right=840, top=330):
        self.left, self.right, self.top = left, right, top
        self.history = None

    def process(self, frame):
        """Return every stage image, plus "rails": the (x, y) points found on each side."""
        output = frame[self.top:, self.left:self.right].copy()
        gray = cv2.cvtColor(output, cv2.COLOR_BGR2GRAY)
        equalized = cv2.equalizeHist(gray)
        blurred = cv2.GaussianBlur(equalized, (5, 5), 5)

        if self.history is None:
            self.history = blurred
        else:
            self.history = cv2.addWeighted(blurred, 1 - HISTORY_WEIGHT, self.history, HISTORY_WEIGHT, 0)

        filtered = line_response(self.history)
        left_points, right_points = find_rails(filtered, output)
        draw_curve(output, left_points, RED)
        draw_curve(output, right_points, BLUE)

        return {"gray": gray, "equalized": equalized, "smoothed": self.history,
                "filtered": filtered, "output": output, "rails": (left_points, right_points)}


def line_response(gray):
    """Strength of thin lines, whether brighter (sunlit rail) or darker (rail on snow)."""
    bright = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, LINE_FILTER)
    dark = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, LINE_FILTER)
    return np.maximum(bright, dark)


def find_rails(filtered, output):
    """Slide one window up each rail and return the points found."""
    rails = [
        {"window": LEFT_WINDOW, "color": GREEN, "points": []},
        {"window": RIGHT_WINDOW, "color": RED, "points": []},
    ]

    for step, top in enumerate(ROWS, start=1):
        bottom = top + ROW_HEIGHT
        middle = top + ROW_HEIGHT // 2
        # the search window narrows as it climbs
        reach = int(WINDOW_WIDTH / 4 + (WINDOW_WIDTH + 10) / step)

        for rail in rails:
            start, end = rail["window"]
            response = filtered[top:bottom, start:end].sum(axis=0)
            offset = int(response.argmax())
            if offset == 0:  # nothing found in this window
                continue

            x = start + offset
            start, end = max(0, x - reach), min(MAX_X, x + reach)
            rail["window"] = (start, end)
            rail["points"].append((x, middle))

            cv2.line(output, (x, middle), (x, middle), WHITE, 5, cv2.LINE_AA)
            cv2.rectangle(output, (start, bottom), (end, top), rail["color"], 1)

    return rails[0]["points"], rails[1]["points"]


def bezier_curve(points, samples=CURVE_SAMPLES):
    """Sample the Bezier curve that has `points` as its control points."""
    n = len(points) - 1
    t = np.linspace(0.0, 1.0, samples)
    basis = np.array([comb(n, i) * t ** (n - i) * (1 - t) ** i for i in range(n + 1)])
    return np.einsum("is,ic->sc", basis, np.array(points)).astype(np.int32)


def draw_curve(image, points, color):
    if not points:
        return
    curve = [(int(x), int(y)) for x, y in bezier_curve(points)]
    for start, end in zip(curve, curve[1:]):
        cv2.line(image, start, end, color, 2, cv2.LINE_AA)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", required=True, help="video file to process")
    parser.add_argument("--leftPoint", type=int, default=450, help="left edge of the crop")
    parser.add_argument("--rightPoint", type=int, default=840, help="right edge of the crop")
    parser.add_argument("--topPoint", type=int, default=330, help="top edge of the crop")
    return parser.parse_args()


def main():
    args = parse_args()
    video = cv2.VideoCapture(args.input)
    if not video.isOpened():
        raise SystemExit(f"Cannot open video: {args.input}")

    tracker = RailTracker(args.leftPoint, args.rightPoint, args.topPoint)
    while True:
        ok, frame = video.read()
        if not ok:
            break
        cv2.imshow("Video", tracker.process(frame)["output"])
        cv2.waitKey(1)
    video.release()


if __name__ == "__main__":
    main()
