<div align="center">

# Train Track Defect Detection

**Rail tracking from a forward-facing train camera, in Python and OpenCV.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

<img src="docs/demo.gif" width="390" alt="Sliding windows and fitted curves following both rails of a synthetic track">

<sub>Output of <code>main.py</code> on a synthetic test track.</sub>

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

No footage is included. To try it on a generated track and rebuild the images on this page:

```bash
pip install Pillow
python docs/make_demo.py
```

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
- The demo above uses clean synthetic footage. Expect worse results with shadows, switches, crossings or sharp curves.

## Author

[Pruthvi Omkar Geedh](https://github.com/pgeedh) · Released under the [MIT License](LICENSE).
