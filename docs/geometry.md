# Glyph geometry

The [geometry runner](../bench/geometry.py) analyzes the released TTFs locally. It uses no OCR, network, or system fallback. The existing build checks for coverage, stroke widths, bounds, digit advances, box joints, feature tables and format parity remain in the unit test suite.

## Run

From the repository root in PowerShell, using Python 3.13 with a Pillow build that supports RAQM:

```powershell
python -m venv work/geometry-env
work/geometry-env/Scripts/python.exe -m pip install -r bench/requirements-geometry.txt
work/geometry-env/Scripts/python.exe -m unittest discover -s tests
work/geometry-env/Scripts/python.exe bench/geometry.py
```

Open `work/geometry/index.html` to explore Pilot and Roboto at 12, 16, 20 and 28 px. The HTML embeds the measured pixels and works offline. To inspect another size or threshold, use a fresh output directory.

```powershell
python bench/geometry.py --fonts outputs/VydnoPilot-Regular.ttf --sizes 10 14 18 --threshold 96 --neighbors 5 --out work/geometry-96
```

Sizes range from 6 to 128 px, ink thresholds from 1 to 255 and neighbor counts from 1 to 20. Run times and pixel values depend on the rasterizer. Compare fonts with identical settings.

## Read the report

- **Similarity** ranks pairs by intersection over union (IoU), breaking ties by structural similarity (SSIM). Enter a character or a pair such as `0O` to filter the shortlist. The overlay marks shared ink in black and differences in blue and orange.
- **Sequences** compares rendered pairs with a possible single-character reading, including `rn/m`, `cl/d`, `vv/w` and `іі/ї`. Similarity to another glyph and actual contact between letters are separate measurements.
- **Spacing** shows contact candidates and selected control pairs. Search for `rn`, `cl`, `AV` or `VV`. The complete table is in spacing.csv.
- **Parts & counters** flags differences from each glyph's own 128 px rendering. A part is an eight-connected island of ink. A counter is a four-connected background region enclosed by ink. Inspect changes for lost dots, closed apertures or filled counters.
- **Matrix** shows the IoU for an alphabet or a set of look-alikes. Click a cell to inspect the actual masks. Cells are rounded to whole percentages. The CSV includes all measured pairs.

## Method and files

The reference repertoire comes from [charset.py](../src/charset.py). Spaces are excluded. Characters absent from the font's Unicode map appear in missing.csv and never enter the ranking. The Ukrainian OCR equivalence rule does not collapse geometrically distinct letters. The rasterizer uses default axes, normal kerning and disabled standard, contextual and discretionary ligatures. The default colon stays active.

The summary JSON contains the shortlist, spacing flags and topology changes. Folder font-1 corresponds to the first argument, font-2 to the second, and so on. Each size contains four files.

| File | Contents |
| --- | --- |
| glyphs.csv | Code point, advance, tight grayscale ink margins in pixels, parts and counters at the measured size and at 128 px |
| iou.csv | Symmetric matrix for every covered character and selected sequences. Blank cells mean the threshold removed all ink from at least one mask. |
| pairs.csv | Detailed results for the three nearest distinct shapes per character by default, all identical nonempty masks, explicit watch pairs and sequences |
| spacing.csv | Ordered pairs within English, Ukrainian, Polish and digits, plus selected timer, code, kerning and sequence probes. Repeated pairs are deduplicated. |

Ink starts at 128 of 255 by default. Align masks by the horizontal center of thresholded ink, to the nearest pixel with a consistent tie rule. Retain the common baseline and actual pixel sizes. No stretching, rotation or vertical registration is applied. Identical tight grayscale shapes at the same vertical offset at 128 px are tagged shared and do not consume the neighbor quota.

IoU divides shared ink pixels by the union. SSIM uses grayscale pixels with a 7 × 7 window and a three-pixel margin around the combined grayscale bounds. Higher values indicate greater similarity. The symmetric Hausdorff distance measures the largest nearest-neighbor separation between the two ink sets, in pixels. Smaller distances indicate greater similarity. SSIM and Hausdorff are computed for the shortlist. Empty masks have no Hausdorff distance.

For spacing, the kerning column is the shaped advance minus the sum of individual advances. The minimum gap estimates blank pixels across shared scanlines using the rounded origin of the second glyph. A negative value indicates overlap of horizontal extents. A blank indicates no shared ink row. The count of lost parts uses the actual shaped pair. A loss with eight-way connectivity is labeled edge if it also occurs with four-way connectivity, or diagonal otherwise. A zero or negative gap without part loss is tight. Kerning, raster rounding and disappearing details can affect these flags. A diagonal contact can occur even with a positive horizontal gap. Treat flags as review candidates, not a measure of recognition accuracy.

## Pilot 0.014

The spacing set now includes pairs from the kerning classes and explicit accent checks. See the [spacing study](pilot-0.014.md) for counts and measurements.

## Pilot 0.013

See the [comparison with 0.012](pilot-0.013.md) for updated contact counts, similarity scores, and OCR results.

## Pilot 0.012 and Roboto Regular

The default run with Pillow 12.1.1 measured 795 non-space Pilot characters and 510 matching code points in the bundled Roboto. The same 9,192 spacing pairs were available in each font at each size.

| Size | Pilot edge | Pilot diagonal | Roboto edge | Roboto diagonal |
| --- | ---: | ---: | ---: | ---: |
| 12 px | 342 | 130 | 217 | 108 |
| 16 px | 298 | 36 | 125 | 29 |
| 20 px | 141 | 24 | 69 | 10 |
| 28 px | 22 | 3 | 21 | 1 |

Pilot's AA triggered an edge flag at all four sizes. At 12 px the rn pair retained a two-pixel gap in Pilot and a one-pixel gap in Roboto. Its overlap with m was 0.459 and 0.893 respectively. The 12 px masks for I and l had IoU 0.174 in Pilot and 1.000 in Roboto. These are thresholded masks. Grayscale differences can remain at IoU 1.
