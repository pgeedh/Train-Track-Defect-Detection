"""Render a synthetic track, track its rails, and save the README figures.

Run from the repository root:  python docs/make_demo.py   (needs Pillow)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

DOCS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOCS.parent))
from main import RailTracker  # noqa: E402

W, H, HORIZON, FRAMES = 1280, 720, 260, 90


def track_frame(n):
    """One 720p frame of a gently curving track seen from the cab."""
    img = np.full((H, W, 3), (190, 175, 160), np.uint8)
    img[HORIZON:] = (62, 70, 78)
    # the same grain every frame keeps the GIF small
    speckle = np.random.default_rng(0).integers(-10, 11, (H - HORIZON, W, 1))
    img[HORIZON:] = np.clip(img[HORIZON:] + speckle, 0, 255)

    bend = 45 * np.sin(2 * np.pi * n / FRAMES)
    ys = np.arange(HORIZON + 20, H)
    depth = (ys - HORIZON) / (H - HORIZON)  # 0 = far, 1 = near
    centre = 645 + bend * (1 - depth) ** 2
    half_gauge = 25 + 125 * depth

    # sleepers scroll towards the camera
    for k in range(18):
        d = ((k + (n % 6) / 6) / 18) ** 2
        if d < 0.06:
            continue
        y = int(HORIZON + d * (H - HORIZON))
        c = 645 + bend * (1 - d) ** 2
        reach = (25 + 125 * d) * 1.45
        cv2.line(img, (int(c - reach), y), (int(c + reach), y), (38, 48, 62), max(2, int(16 * d)), cv2.LINE_AA)

    for side in (-1, 1):
        xs = centre + side * half_gauge
        pts = np.stack([xs, ys], axis=1).astype(np.int32)
        cv2.polylines(img, [pts], False, (232, 232, 236), 5, cv2.LINE_AA)
    return img


def labelled(label, image):
    """Put a caption bar above one stage image."""
    if image.ndim == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    bar = np.full((34, image.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, label, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (30, 30, 30), 1, cv2.LINE_AA)
    return np.vstack([bar, image])


def main():
    tracker = RailTracker()
    results = [tracker.process(track_frame(n)) for n in range(FRAMES)]

    gif = [
        Image.fromarray(cv2.cvtColor(r["output"], cv2.COLOR_BGR2RGB)).quantize(48, dither=Image.Dither.NONE)
        for r in results[::3]
    ]
    gif[0].save(DOCS / "demo.gif", save_all=True, append_images=gif[1:], duration=100, loop=0, optimize=True)

    stages = ("gray", "equalized", "smoothed", "filtered", "output")
    panels = [labelled(f"{i} {name}", results[-1][name]) for i, name in enumerate(stages, start=1)]
    gap = np.full((panels[0].shape[0], 8, 3), 255, np.uint8)
    row = [part for panel in panels for part in (panel, gap)][:-1]
    cv2.imwrite(str(DOCS / "stages.png"), np.hstack(row))


if __name__ == "__main__":
    main()
