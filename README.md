# Vydno

Vydno is a typeface for user interfaces and games. We want players to read a timer at a glance and OCR engines and vision models to recover the exact value from a screenshot. We test each goal separately.

**Vydno Pilot 0.001** is the first prototype. Download the [interactive specimen](outputs/Vydno.html) and open it in a browser. The font is embedded, so the page works offline. Edit the first line or start the timer at the bottom. The comparison line uses Segoe UI when the browser can access it.

## What's included

- Regular in [TTF](outputs/VydnoPilot-Regular.ttf) for desktop use and [WOFF2](outputs/VydnoPilot-Regular.woff2) for the web.
- 48 code points including the space, with tabular digits and a subset of Latin and Ukrainian Cyrillic letters for short labels.
- A [Windows OCR benchmark](docs/ocr.md) and [raw results](docs/ocr-0.001.csv).

```text
0123456789  +-./:
І В Н О Р Ч а д и к н о с у х і ї
B H I O P V a c d i l n o x y
```

Some Latin and Cyrillic letters share outlines. Identical pixels alone cannot tell you which script a character belongs to. The pilot has no custom kerning or manual hinting yet.

## License

The [SIL Open Font License 1.1](OFL.txt) covers the TTF and WOFF2 fonts, the font embedded in the specimen, and the source outlines in [src/outlines.py](src/outlines.py). There are no Reserved Font Names.

You can use Vydno in commercial games and apps. When redistributing the font files, include [OFL.txt](outputs/OFL.txt) with the copyright notice. Distribute modified fonts under the same license. The OFL prohibits selling the font on its own.

The OFL applies only to the components listed above. The build scripts, tests, OCR tools, and specimen page code have no separate license yet.

## Build and test

Tested on Windows with Python 3.13. Run these commands in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The build regenerates `outputs/`. Edit [src/outlines.py](src/outlines.py) for outlines, [src/build.py](src/build.py) for metrics and version information, and [src/specimen.html](src/specimen.html) for the interactive page.

Coordinates start at the baseline, with positive Y pointing up. The font uses 1,000 units per em, a cap height of 720, an x-height of 532, and a digit advance of 614. A `-` prefix marks a hole and `+` marks an additional filled contour.

Tests check character coverage, bounds, metrics, licensing, TTF and WOFF2 consistency, and the embedded font. They also verify that selected characters rasterize differently. Distinct raster masks alone cannot establish legibility.

## Roadmap

| Stage | Design work | Evaluation |
| --- | --- | --- |
| 0.001 · complete | Digits and short labels | Build, specimen, and baseline OCR results |
| 0.002 · next | Colon, zero, and spacing around digits | Compare with 0.001 on timers and previously unseen values |
| Ukrainian UI | All 33 uppercase and 33 lowercase letters, apostrophes, punctuation, and spacing | Check buttons, settings, and notifications for font fallback |
| Latin | Basic Latin, Polish letters, and mixed-script identifiers | Test words and codes separately and group errors by character pair |
| Game HUD | Weight, background, video compression, and size | Measure human response time and errors separately from OCR and vision model accuracy |

For human testing, we plan to show random values briefly, alternate between unlabeled fonts, and record accuracy and response time. We will also compare digits at equal visible heights. Test results will guide whether to develop separate UI and HUD styles. Monospaced and variable versions are still under consideration.
