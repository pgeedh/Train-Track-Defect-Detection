"""Download two openly licensed cab-ride clips, track them and save the README figures.

Run from the repository root:  python docs/make_demo.py   (needs Pillow)
The clips (about 115 MB) are cached in footage/. Sources and licences are in the README.
"""
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
sys.path.insert(0, str(ROOT))
from main import RailTracker  # noqa: E402

FOOTAGE = ROOT / "footage"
SECONDS = 6
KEEP_EVERY = 3  # of the clips' 25 frames per second
HEIGHT = 390  # rows of each crop to show; the search stays within these

CLIPS = {
    "daylight": {"file": "ChS6-005 cab ride, Okulovka - Uglovka.webm", "start": 170, "crop": (340, 730, 260)},
    "snow": {"file": "ChS200-006 cab ride, Tosno station.webm", "start": 10, "crop": (560, 950, 330)},
}


def download(name):
    path = FOOTAGE / name
    if not path.exists():
        print(f"downloading {name}")
        FOOTAGE.mkdir(exist_ok=True)
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name)
        request = urllib.request.Request(url, headers={"User-Agent": "rail-tracker-demo/1.0"})
        with urllib.request.urlopen(request) as response:
            data = response.read()
        path.write_bytes(data)
    return path


def track(clip):
    """Run a fresh tracker over one segment and return every frame's stages."""
    video = cv2.VideoCapture(str(download(clip["file"])))
    video.set(cv2.CAP_PROP_POS_MSEC, clip["start"] * 1000)
    tracker = RailTracker(*clip["crop"])
    results = []
    for _ in range(SECONDS * 25):
        ok, frame = video.read()
        if not ok:
            raise SystemExit(f"Could not read {clip['file']}")
        results.append(tracker.process(frame))
    video.release()
    return results


def labelled(label, image):
    """Put a caption bar above an image."""
    if image.ndim == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    bar = np.full((34, image.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, label, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (30, 30, 30), 1, cv2.LINE_AA)
    return np.vstack([bar, image])


def side_by_side(panels):
    gap = np.full((panels[0].shape[0], 8, 3), 255, np.uint8)
    return np.hstack([part for panel in panels for part in (panel, gap)][:-1])


def main():
    runs = {name: track(clip) for name, clip in CLIPS.items()}

    gif = []
    for results in list(zip(*runs.values()))[::KEEP_EVERY]:
        frame = side_by_side([labelled(name, r["output"][:HEIGHT]) for name, r in zip(runs, results)])
        image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        gif.append(image.quantize(192, dither=Image.Dither.NONE))
    gif[0].save(DOCS / "demo.gif", save_all=True, append_images=gif[1:], duration=120, loop=0, optimize=True)

    last = runs["daylight"][-1]
    stages = ("gray", "equalized", "smoothed", "filtered", "output")
    cv2.imwrite(str(DOCS / "stages.png"),
                side_by_side([labelled(f"{i} {name}", last[name][:HEIGHT]) for i, name in enumerate(stages, start=1)]))


if __name__ == "__main__":
    main()
