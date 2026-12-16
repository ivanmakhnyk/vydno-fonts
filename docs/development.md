# Developing Vydno

[Project overview](../README.md) · [Playground](https://ivanmakhnyk.github.io/vydno-fonts/) · [OCR results](ocr.md)

## Build and test

Tested on Windows with Python 3.13. Run these commands in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The build writes the Pilot TTF and WOFF2, copies the license, embeds the WOFF2 in `outputs/Vydno.html`, and generates the playground catalog in `outputs/fonts.js`. It leaves the static site source files and reference fonts in place.

## Where to make changes

| File | Purpose |
| --- | --- |
| [src/outlines.py](../src/outlines.py) | Character mapping, advances, and outlines |
| [src/build.py](../src/build.py) | Metrics, version, font output, and catalog |
| [src/specimen.html](../src/specimen.html) | Template for the standalone specimen |
| [outputs/index.html](../outputs/index.html), [playground.css](../outputs/playground.css), [playground.js](../outputs/playground.js) | Editable playground layout, styles, and controls |
| [tests/test_pilot.py](../tests/test_pilot.py) | Font and site checks |

Coordinates start at the baseline, with positive Y pointing up. The font uses 1,000 units per em, a cap height of 720, an x-height of 532, and a digit advance of 614. A `-` prefix marks a hole and `+` marks an additional filled contour.

## Verify a change

Tests check character coverage, bounds, metrics, licensing, TTF and WOFF2 consistency, and the embedded font. They also verify that selected characters rasterize differently. Distinct raster masks alone cannot establish legibility. The catalog test compares the character ranges against each font's Unicode map and checks for license files.

1. Run the build and tests above. Review changes in `outputs/` and commit rebuilt files with their sources.
2. Open `outputs/index.html` in a browser. Try the timer and Cyrillic samples, switch backgrounds, and check the smallest size. Type `Hello!` to see the Pilot fallback warning. Move a row by dragging and using the arrow keys. Check bold and italic together, then confirm that Reset restores all fonts and their order.
3. Open `outputs/Vydno.html` and select several comparison fonts. Confirm that edits update every visible line, then start the timer. The digit positions should stay fixed as values change.
4. For changes to digits or spacing, follow the [Windows OCR procedure](ocr.md). Compare `work/ocr.csv` with the [original baseline](ocr-0.001.csv) and [Roboto reference](ocr-roboto-0.001.csv). Keep both files for regression checks.

## Add a typeface

The catalog discovers every `outputs/Vydno*.woff2` file. Build one web font per Vydno face, with a unique full name. For reference fonts, use `regular.ttf` and `italic.ttf` in a dedicated subdirectory under `outputs/reference/`. If the files lack a variable weight axis covering 400 and 700, also provide `bold.ttf` and `bolditalic.ttf`. Include the family's OFL.txt and update the footer links and [credits](license.md). Run the build again.

## Publish the playground

GitHub Pages serves the root of `gh-pages`. The branch contains the contents of `outputs/`. To publish a tested change from a checkout containing the relevant commits, run the following command from the repository root.

```sh
git subtree push --prefix=outputs origin gh-pages
```

Check the [live playground](https://ivanmakhnyk.github.io/vydno-fonts/) after the Pages build completes. Keep the original commits when merging a published branch so that future subtree pushes share its history.

## Roadmap

| Stage | Design work | Evaluation |
| --- | --- | --- |
| 0.001 · complete | Digits and short labels | Build, specimen, and baseline OCR results |
| 0.002 · next | Colon, zero, and spacing around digits | Compare with 0.001 on timers and previously unseen values |
| Ukrainian UI | All 33 uppercase and 33 lowercase letters, apostrophes, punctuation, and spacing | Check buttons, settings, and notifications for font fallback |
| Latin | Basic Latin, Polish letters, and mixed-script identifiers | Test words and codes separately and group errors by character pair |
| Game HUD | Weight, background, video compression, and size | Measure human response time and errors separately from OCR and vision model accuracy |

For human testing, we plan to show random values briefly, alternate between unlabeled fonts, and record accuracy and response time. We will also compare digits at equal visible heights. Test results will guide whether to develop separate UI and HUD styles. Monospaced and variable versions are still under consideration.
