# Developing Vydno

[Project overview](../README.md) · [Playground](https://ivanmakhnyk.github.io/vydno-fonts/) · [OCR results](pilot-0.014.md)

## Build and test

Tested on Windows with Python 3.13. Run these commands in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/build.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The build generates [the four 0.050 families](family-050.md) under `outputs/family`. The build writes the Pilot TTF and WOFF2, copies the license, embeds the WOFF2 in `outputs/Vydno.html`, and generates the playground catalog in `outputs/fonts.js`. It reads the final WOFF2 to build `outputs/glyph-data.js` for the [Glyphs page](https://ivanmakhnyk.github.io/vydno-fonts/glyphs.html). It leaves the static site source files and reference fonts in place.

## Geometric analysis

[Measure glyphs and spacing](geometry.md) with the optional analysis dependencies. The offline report includes overlap matrices, shape comparisons, spacing flags and changes in parts and counters.

## Local recognition tests

[Run PaddleOCR, EasyOCR and native Tesseract](local-ocr.md) on the same images and compare exact matches and character error rates. The optional OCR dependencies are isolated from the build.

## Where to make changes

| File | Purpose |
| --- | --- |
| [src/outlines.py](../src/outlines.py) | Character mapping, advances, and outlines |
| [src/letters.py](../src/letters.py), [src/cyrillic.py](../src/cyrillic.py), [src/symbols.py](../src/symbols.py) | Additional outlines, shared geometry, and diacritics |
| [western.py](../src/western.py) | Latin letter construction and accents |
| [terminal.py](../src/terminal.py) | Box drawing and block geometry |
| [technical.py](../src/technical.py), [icons.py](../src/icons.py) | Math, Greek variables, keyboard, UI, and games |
| [operators.py](../src/operators.py) | Optional operator glyphs for the OpenType `dlig` feature |
| [src/charset.py](../src/charset.py) | Required release characters by group |
| [tests/test_repertoire.py](../tests/test_repertoire.py) | Alphabet coverage, catalog, and stroke checks |
| [outputs/glyphs.html](../outputs/glyphs.html), [glyphs.js](../outputs/glyphs.js), [glyphs.css](../outputs/glyphs.css) | Searchable Unicode inventory |
| [src/build.py](../src/build.py) | Metrics, version, font output, and catalog |
| [src/specimen.html](../src/specimen.html) | Template for the standalone specimen |
| [outputs/index.html](../outputs/index.html), [playground.css](../outputs/playground.css), [playground.js](../outputs/playground.js) | Editable playground layout, styles, and controls |
| [tests/test_pilot.py](../tests/test_pilot.py) | Font and site checks |

Coordinates start at the baseline, with positive Y pointing up. The font uses 1,000 units per em, a cap height of 720, an x-height of 532, and a digit advance of 614. A `-` prefix marks a hole and `+` marks an additional filled contour.

## Verify a change

Tests check character coverage, bounds, metrics, licensing, TTF and WOFF2 consistency, and the embedded font. They also verify that selected characters rasterize differently. Distinct raster masks alone cannot establish legibility. The catalog test compares the character ranges against each font's Unicode map and checks for license files.

1. Run the build and tests above. Review changes in `outputs/` and commit rebuilt files with their sources.
2. Open `outputs/index.html` in a browser. Try the timer and Cyrillic samples, switch backgrounds, and check the smallest size. Type `漢` to see the Pilot fallback warning. Move a row by dragging and using the arrow keys. Check bold and italic together, then confirm that Reset restores all fonts and their order.
3. Open `outputs/Vydno.html` and select several comparison fonts. Confirm that edits update every visible line, then start the timer. The digit positions should stay fixed as values change.
4. For changes to digits or spacing, follow the [Windows OCR procedure](ocr.md). Compare `work/ocr.csv` with the [original baseline](ocr-0.001.csv) and [Roboto reference](ocr-roboto-0.001.csv). Keep both files for regression checks.

## Coverage and weight

Version 0.017 maps 798 code points to 775 encoded glyphs. The font has 802 glyphs including 21 discretionary ligatures, a timer colon, two alternate zeros, two label digits, and the missing-glyph placeholder. Several code points share a glyph. Spaces have nonzero advances and no visible outline. The Ukrainian, English, and Polish sets contain 66, 52, and 64 precomposed letters, respectively, with 136 distinct letters across the sets.

The build applies minimum sidebearings to uppercase and lowercase letters after assembling accents. Review the final metrics in the generated inventory when changing outlines. Pair adjustments in the OpenType `kern` feature are separate from the individual advances. Check the effect with kerning enabled and disabled.

The stroke test rasterizes at 1,000 pixels per em, then measures a scanline through a representative stroke of each letter in those three alphabets. Latin letters with a canonical base and accent reuse the base probes. Probe coordinates avoid joins and terminals. The test corrects diagonal widths by slope. The targets are 114 units for capitals and 109 for lowercase letters with a 13-unit tolerance. Review the probe location whenever the skeleton changes. This test catches weight regressions at sampled positions. It cannot assess optical balance or readability by itself.

The Vydno timer spacing checkbox enables `ss01` for Pilot. Verify the alternate alongside code ligatures, then reset. Reference fonts should stay unchanged. The specimen also applies it to the live clock.

Grid tests compare edge pixels at 1,000 ppem for light, heavy, and double joins in a 614 × 1,150 cell. The operator tests check the substitution table and advances in both font formats. Try the Operators preset with Code ligatures on and off at zero tracking. Greek letters are intended for variables. The font has no OpenType MATH table or full Greek orthography.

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
| 0.002 · prototype | Eleven additional Cyrillic letters | Check letter pairs, stem weights, and fallback |
| 0.010 · complete | Ukrainian, English, Polish, printable ASCII, and symbols | Coverage and stroke checks, glyph inventory, and browser previews |
| 0.011 · complete | Extended Latin, grid cells, icons, formulas, and optional code ligatures | Check stroke weights, joins, substitutions, and presets |
| 0.012 · complete | Optional timer spacing, capital Ї and lowercase l | [Paired OCR measurements](ocr-0.012.md) |
| 0.013 · complete | Letter spacing, pair kerning, digits and diacritics | [Geometry and recognition results](pilot-0.013.md) |
| 0.014 · complete | Word spacing and [kerning classes](../src/kerning.py) | [Spacing study and held-out game lines](pilot-0.014.md) |
| 0.015 · complete | Optional spacing profiles | [OCR and participant study](pilot-0.015.md) |
| 0.050 · preview | Four families and six variable fonts | [Family comparison](family-050.md) |
| 0.017 | Narrower code zero and distinct label digits | [OCR comparison](pilot-0.017.md) |
| 0.016 · draft | Optional narrow zero and wider word spacing | [Paired challenge and regression checks](pilot-0.016.md) |
| Ukrainian UI | Review spacing and punctuation in context | Check buttons, settings, and notifications for font fallback |
| Latin | Review Polish accents and mixed-script identifiers | Test words and codes separately and group errors by character pair |
| Game HUD | Weight, background, video compression, and size | Measure human response time and errors separately from OCR and vision model accuracy |

For human testing, we plan to show random values briefly, alternate between unlabeled fonts, and record accuracy and response time. We will also compare digits at equal visible heights. Include the new families in future human trials.

## Font downloads

Run `python src/build.py` to refresh the six reproducible ZIPs and the browser manifest in `outputs/downloads`. Commit them alongside the matching binaries. Each archive contains only Vydno fonts and the OFL. The family version and Pilot reference version are independent.

After merging, pushing a new version tag such as `v0.051` triggers the release workflow. It checks the tagged archives against the fonts and drafts a GitHub Release. Review the assets and release notes before publishing. Pages deployment remains separate.
