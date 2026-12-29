<div align="center">

# Train Track Defect Detection

**Rail tracking from a forward-facing train camera, in Python and OpenCV.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

<img src="docs/demo.gif" width="788" alt="Fitted curves following both rails in daylight and in snow">

<sub>Real cab-ride footage processed by <code>main.py</code>. <a href="#footage-credits">Footage credits</a></sub>

</div>

## Status

The goal is to find track defects from a moving train. The code currently does the first step: **it locates both rails in each frame and fits a curve to each one.** It does not yet classify or report defects.

## Quick start

```bash
git clone https://github.com/pgeedh/Train-Track-Defect-Detection.git
cd Train-Track-Defect-Detection
pip install -r requirements.txt
python main.py --input path/to/video.mp4
```

No footage is stored in the repository. To download the demo clips (about 115 MB) and rebuild the images on this page:

```bash
pip install Pillow
python docs/make_demo.py
```

Then run the tracker on the downloaded clips:

```bash
python main.py -i "footage/ChS6-005 cab ride, Okulovka - Uglovka.webm" --leftPoint 340 --rightPoint 730 --topPoint 260
python main.py -i "footage/ChS200-006 cab ride, Tosno station.webm" --leftPoint 560 --rightPoint 950 --topPoint 330
```

The crop values suit the segments shown above (from 2:50 and 0:10). Elsewhere in these clips the camera moves off the track.

## How it works

![The five processing stages, from grayscale crop to fitted rails](docs/stages.png)

1. **Crop** each frame to the region that contains the track, then convert it to grayscale.
2. **Equalize** the histogram to raise contrast.
3. **Blur and blend**: a Gaussian blur, then a weighted average (20% current frame, 80% history) to suppress flicker.
4. **Filter** with a 5×5 vertical-line kernel so the rails stand out.
5. **Search and fit**: 20 sliding windows per rail step from the bottom of the frame upward, and a Bézier curve is drawn through the points they find.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `-i`, `--input` | required | Video file to process |
| `--leftPoint` | `450` | Left edge of the crop, in pixels |
| `--rightPoint` | `840` | Right edge of the crop, in pixels |
| `--topPoint` | `330` | Top edge of the crop, in pixels |

## Limitations

- The defaults and search windows are tuned for **1280×720** video with the track near the centre. Other cameras need different crop values, and may need changes to the window positions in [`main.py`](main.py).
- Keep the crop 390 px wide (`rightPoint - leftPoint`), since the search windows assume that width.
- Curves wobble where the rails are faint, as in the snow clip.
- When the camera moves off the track, the tracker still draws curves; it has no confidence check.
- Night footage, switches, crossings and sharp curves are untested.

## Footage credits

Both clips are from Wikimedia Commons under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The images on this page are excerpts, cropped and annotated by the tracker.

- [ChS6-005 cab ride, Okulovka – Uglovka](https://commons.wikimedia.org/wiki/File:ChS6-005_cab_ride,_Okulovka_-_Uglovka.webm) by [TrainTrip](https://www.youtube.com/channel/UC42augjhEqQJcYKbLslCcVA) (daylight)
- [ChS200-006 cab ride, Tosno station](https://commons.wikimedia.org/wiki/File:ChS200-006_cab_ride,_Tosno_station.webm) by [TrainTrip](https://www.youtube.com/channel/UC42augjhEqQJcYKbLslCcVA) (snow)

## Author

[Pruthvi Omkar Geedh](https://github.com/pgeedh) · Code released under the [MIT License](LICENSE).
