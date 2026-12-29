"""Score the tracker against hand-marked rail positions.

Run from the repository root:  python docs/evaluate.py
"""
import cv2
import numpy as np

from make_demo import CLIPS, download  # also puts the repository root on the path
from main import RailTracker, bezier_curve

WARMUP_FRAMES = 75  # frames the tracker sees up to and including the marked one
TOLERANCE = 8  # pixels
ROWS = [120, 180, 240, 300, 345]  # heights in the crop where rails were marked

# (clip, seconds): (left rail x, right rail x) at each of ROWS, in crop pixels
LABELS = {
    ("daylight", 64): ([182, 165, 144, 119, 98], [198, 204, 210, 216, 221]),
    ("daylight", 118): ([154, 132, 109, 87, 68], [182, 188, 194, 200, 205]),
    ("daylight", 171): ([192, 170, 148, 126, 109], [239, 246, 252, 259, 264]),
    ("daylight", 174): ([160, 139, 119, 98, 81], [200, 207, 214, 221, 227]),
    ("snow", 3): ([136, 138, 139, 140, 141], [168, 193, 230, 268, 295]),
    ("snow", 11): ([116, 116, 115, 114, 113], [161, 190, 220, 255, 280]),
    ("snow", 14): ([105, 106, 107, 109, 111], [159, 185, 215, 245, 268]),
    ("snow", 17): ([100, 101, 99, 98, 97], [180, 208, 235, 265, 288]),
}


def errors(name, seconds, truth):
    """Horizontal distance from each marked point to the fitted curve."""
    clip = CLIPS[name]
    video = cv2.VideoCapture(str(download(clip["file"])))
    video.set(cv2.CAP_PROP_POS_MSEC, (seconds - WARMUP_FRAMES / 25) * 1000 + 40)
    tracker = RailTracker(*clip["crop"])
    for _ in range(WARMUP_FRAMES):
        result = tracker.process(video.read()[1])
    video.release()

    found = []
    for points, marked in zip(result["rails"], truth):
        if not points:  # a missing rail counts as wrong
            found += [np.inf] * len(ROWS)
            continue
        x, y = bezier_curve(points, 400).T
        order = np.argsort(y)
        found += list(np.abs(np.interp(ROWS, y[order], x[order]) - marked))
    return found


def main():
    for name in CLIPS:
        scores = [e for (clip, seconds), truth in LABELS.items() if clip == name
                  for e in errors(name, seconds, truth)]
        within = np.mean(np.array(scores) <= TOLERANCE)
        print(f"{name:9} within {TOLERANCE} px: {within:.0%}   median error: {np.median(scores):.1f} px")


if __name__ == "__main__":
    main()
