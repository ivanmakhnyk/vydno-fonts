# Pilot 0.013 compared with 0.012

Pilot 0.013 gives projecting strokes more space and tightens selected pairs such as AV, ТА and То. It shortens the lower terminal of 3 and the crossbar of 4, squares the shoulder of 5 and rounds both bowls of 8. Digit advances remain 614 units. The slash retains its original shape with extra space after 2. Changes to double acutes, rings, carons and ogoneks help keep marks distinct.

![Pilot 0.012 on the left and 0.013 on the right, with digits, repeated letters, accents and text](ocr-0.013/comparison.png)

## Geometry

The [geometry runner](geometry.md) tested 9,192 ordered pairs per size with kerning enabled and an ink threshold of 128. Counts combine edge and diagonal contact candidates. IoU measures the fraction of shared ink in the union of two aligned masks. Lower overlap means the masks differ more.

| Size | Contacts 0.012 → 0.013 | 8/B IoU | 5/S IoU |
| --- | ---: | ---: | ---: |
| 12 px | 472 → 0 | 0.622 → 0.605 | 0.531 → 0.500 |
| 16 px | 334 → 0 | 0.685 → 0.592 | 0.745 → 0.621 |
| 20 px | 165 → 0 | 0.553 → 0.518 | 0.635 → 0.616 |
| 28 px | 25 → 0 | 0.665 → 0.620 | 0.690 → 0.609 |

The same contact check at additional sizes found remaining cases at 10 px (720 → 49), 11 px (546 → 51), 13 px (270 → 8), 14 px (252 → 10) and 15 px (297 → 24). No contacts were flagged at 17, 18, 22, 24 or 32 px in 0.013. The 12 px topology check still flags Å, å, ķ and ů. Rasterization varies by platform. Human reading speed and accuracy have yet to be measured.

## Recognition

[Paired readings](ocr-0.013/local.csv) use the [local OCR benchmark](local-ocr.md) with PaddleOCR, EasyOCR and native Tesseract. Run each build separately with `--effects clean small blur` using the default sizes. Both builds have the same family name. The 0.012 readings come from the earlier paired run with Roboto. Ukrainian scoring allows г/ґ and Г/Ґ substitutions only within the same case.

| Group | Attempts per build | Strict 0.012 → 0.013 | Accepted 0.012 → 0.013 |
| --- | ---: | ---: | ---: |
| Ukrainian | 360 | 236 → 243 | 268 → 278 |
| English | 216 | 206 → 204 | 206 → 204 |
| Codes | 216 | 82 → 83 | 82 → 83 |
| Timers | 216 | 142 → 142 | 142 → 142 |
| Total | 1,008 | 666 → 672 | 698 → 707 |

Across 6,876 characters, strict character error rate fell from 7.50% to 7.08% and adjusted CER from 6.89% to 6.52%. Accepted lines changed from 288 to 289 for PaddleOCR, 160 to 159 for EasyOCR and 250 to 259 for Tesseract. These samples informed design choices and are descriptive.

## Windows OCR

[Timer readings](ocr-0.013/timers.csv) use 96 held-out MM:SS values per size at 12, 16, 20 and 28 px. From the sorted list of 3,600 values, remove the 64 tuning values sampled with Python Random seed 1317, sort again and sample 96 with seed 1318. Use [timers](../bench/compare.py) to render a 240 × 64 canvas and a bilinear 160 × 43 copy. Score exact lines with the en-US recognizer.

| Mode | Native / 384 | Reduced / 384 | Total / 768 |
| --- | ---: | ---: | ---: |
| Default | 289 → 310 | 145 → 146 | 434 → 456 |
| Timer spacing (ss01) | 282 → 270 | 172 → 171 | 454 → 441 |

The optional wider colon lost ground, especially at native 12 px (56 → 45 of 96). Keep the default spacing for this workload. The separate [short digit check](ocr-0.013/windows.csv) with [bench/run.py](../bench/run.py) yielded 48/48 native and 30/48 reduced matches for Pilot, versus 46/48 and 36/48 for Roboto.
