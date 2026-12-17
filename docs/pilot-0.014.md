# Pilot 0.014 spacing study

The space and nonbreaking space advance from 270 to 320 units. Narrow nonbreaking space advances from 190 to 225. The compiled glyf and GSUB tables match 0.013 byte for byte. Only those three advances changed. The 614-unit digits, colon, timer alternate, discretionary ligatures and grid cells retain their metrics.

## Pair spacing

[Kerning classes](../src/kerning.py) group precomposed letters by canonical base and deduplicate shared glyphs. Separate lookups prevent overlapping second-side classes from masking adjustments. Dotted i forms including ї and ï retain full clearance. Rounded ö and ō retain the To adjustment.

| Pair | Right + left | Kern | Final gap | Target |
| --- | ---: | ---: | ---: | ---: |
| Ту | 88 | −56 | 32 | 25–40 |
| Уд | 88 | −56 | 32 | 25–40 |
| РА | 88 | −46 | 42 | 35–50 |
| Гр | 126 | −54 | 72 | 60–80 |
| Т. | 108 | −72 | 36 | 20–50 |
| Г. | 108 | −72 | 36 | 20–50 |
| To and Tó | 94 | −65 | 29 | 29 |

The [geometry check](geometry.md) found zero edge, diagonal or tight flags among 10,421 ordered pairs at each of 12, 16, 20 and 28 px with threshold 128. This includes the expanded classes and explicit accent checks. The visual review below uses 0.013 above 0.014 at each size. Word boundaries are clearer in Нова гра and the gaps beneath Т and Г are smaller.

![Paired lines at 12, 14, 16 and 24 pixels](ocr-0.014/spacing.png)

## Recognition

Run each TTF separately using the [local OCR environment](local-ocr.md). The baseline is a80e4ca and the space-only build is 3de93ed. The [40 new Ukrainian game lines](../bench/game-lines.txt) were fixed before class design and excluded from tuning. The standard set uses PaddleOCR, EasyOCR and Tesseract. The separate holdout uses Tesseract. Both cover four effects and 12, 16, 20 and 28 px.

```powershell
python bench/local_ocr.py --fonts outputs/VydnoPilot-Regular.ttf --effects clean small blur dark --out work/standard
python bench/local_ocr.py --fonts outputs/VydnoPilot-Regular.ttf --effects clean small blur dark --game-lines --engines tesseract --out work/game
```

Accepted scores allow same-case Ukrainian г/ґ substitutions. Space-only errors are strict mismatches that disappear after removing ordinary spaces from both strings.

| Data | Build | Strict | Accepted | Space-only errors |
| --- | --- | ---: | ---: | ---: |
| [Standard](ocr-0.014/standard.csv) / 1,344 | 0.013 | 911 | 958 | 11 |
| Standard | Spaces only | 919 | 967 | 1 |
| Standard | 0.014 | 919 | 967 | 1 |
| [Game](ocr-0.014/game.csv) / 640 | 0.013 | 555 | 571 | 34 |
| Game | Spaces only | 587 | 603 | 11 |
| Game | 0.014 | 581 | 597 | 9 |

The standard gain came from word spacing. On blurred standard images, accepted lines fell from 238 to 237 of 336. On the game holdout, class kerning cost six accepted lines relative to spaces alone (two small, three blurred, one dark), despite two fewer space-only errors. The combined build gained 26 accepted game lines over 0.013. No settings were changed after reviewing these results.
