# Vydno 0.050 · Family preview

[Download files](../outputs/family) · [Build instructions](development.md) · [OCR results](family-050.csv)

![Ukrainian and Latin samples across the four families](family-050.png)

## Design and build

These milestones ship together in this preview. Pilot 0.017 stays available for comparison. Its TTF checksum is pinned in the test suite.

| Stage | Implementation |
|---|---|
| 0.018 | Shared contours, OpenType features and design parameters in `src/family.py` |
| 0.019 | Sans for reading, 532-unit x-height and 340-unit spaces |
| 0.020 | UI with 94% horizontal scale, 550-unit x-height and 325-unit spaces |
| 0.021 | HUD with 102% horizontal scale, 562-unit x-height, extra tracking and 400-unit spaces |
| 0.022 | Mono with a 640-unit cell, 544-unit x-height and multi-cell discretionary operators |
| 0.030 | Regular, Medium, SemiBold and Bold at 400, 500, 600 and 700 |
| 0.040 | Separate 10° italics for Sans and Mono with a single-storey Latin and Cyrillic a |
| 0.050 | Continuous weight interpolation for all four upright families and both italics |

Install either the static TTFs or the variable TTFs for a family to avoid duplicate style names. For the web, serve WOFF2. Each folder includes the license. The playground weight slider affects variable files only. The bold toggle selects the endpoints. UI and HUD have no native italic. The playground marks simulated styles.

The builder offsets matching contour points along local normals for the bold master, preserving topology for interpolation. Medium and SemiBold are instances of the variable font. Italics use a separate design space. Most italic shapes use a shear, with a redrawn construction for a and its accents. Box and block graphics retain their joins and stay upright. Mono disables GPOS to keep fixed columns even with optional features. Enable `dlig` to substitute operators while retaining their original cell counts.

## Evaluation

Use the [local OCR environment](local-ocr.md). Run from the repository root with the desktop variable files from Google Fonts in `work` for [JetBrains Mono](https://github.com/google/fonts/tree/main/ofl/jetbrainsmono) and [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans). Those two reference files are used only for the local benchmark.

```powershell
$fonts = (Get-ChildItem outputs/family/*/*-Regular.ttf).FullName
python bench/geometry.py --fonts $fonts --out work/geo50final
work/ocr/Scripts/python.exe -X utf8 bench/local_ocr.py --fonts $fonts outputs/VydnoPilot-Regular.ttf outputs/reference/roboto/regular.ttf outputs/reference/inter/regular.ttf outputs/reference/robotomono/regular.ttf work/JetBrainsMono.ttf work/IBMPlexSans.ttf --engines tesseract --effects clean small dark blur --out work/ocr50final
```

Tesseract used default features for every font, with clean, reduced, dark and blurred samples at 12, 16, 20 and 28 px. Each face has 448 readings. Accepted scoring tolerates only same-case Ukrainian г/ґ swaps. This short suite differs from the 15,600-line Pilot challenge. Compare scores only within this run.

| Font | Exact | Accepted | Ukrainian | English | Codes | Timers |
|---|---:|---:|---:|---:|---:|---:|
| Vydno HUD Regular | 301 | 344 | 143 | 94 | 19 | 88 |
| Vydno Mono Regular | 312 | 358 | 155 | 94 | 20 | 89 |
| Vydno Sans Regular | 306 | 353 | 151 | 90 | 24 | 88 |
| Vydno UI Regular | 290 | 335 | 145 | 90 | 20 | 80 |
| Vydno Pilot Regular | 309 | 356 | 150 | 91 | 27 | 88 |
| Roboto Regular | 289 | 322 | 135 | 84 | 24 | 79 |
| Inter Regular | 286 | 323 | 135 | 87 | 19 | 82 |
| Roboto Mono Regular | 287 | 332 | 151 | 96 | 18 | 67 |
| JetBrains Mono Regular | 311 | 357 | 155 | 95 | 20 | 87 |
| IBM Plex Sans Regular | 295 | 330 | 134 | 86 | 20 | 90 |

Group columns show accepted counts. Mono led JetBrains Mono by just one line. Sans, HUD and UI trailed Pilot overall. UI lost eight timers versus Pilot and HUD lost eight codes. All four beat Roboto Regular overall, though HUD, Mono and UI lagged it on codes.

All 166,736 pair renders across the four Regular faces were clear at the tested sizes.

The spacing test covers selected pairs in upright Regular at a raster threshold of 128. It does not certify every possible string, weight or italic. The new families still need optical review of dense shapes and small counters, especially in heavy weights. No participants have tested reading speed or fatigue in this preview.
