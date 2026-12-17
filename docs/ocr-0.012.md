# Pilot 0.012 recognition checks

[English and timer readings](ocr-0.012/compare-en.csv) · [Ukrainian readings](ocr-0.012/compare-ukr.csv) · [Prior timer study](timers-0.011.md) · [Prior stress tests](stress-0.011.md)

These are exact string matches on black text on white. Multiple views of one string are correlated. The tests measure the behavior of two particular OCR engines. They do not measure human reading speed or establish a ranking of fonts.

## Timer spacing

Pilot's default colon is unchanged. The optional OpenType set `ss01` moves the same two dots right by 40 font units and adds 80 to the advance. Digit widths and the dotted zero are unchanged. Apply this setting to the timer element only. It affects every colon in the selected span.

Windows OCR en-US read 40 new MM:SS values per cell. Both columns use 0.012, rendered with the feature disabled or enabled. The smaller image is a bilinear reduction from 240 × 64 to 160 × 43.

| Original size | Native default | Native ss01 | Reduced default | Reduced ss01 |
| --- | ---: | ---: | ---: | ---: |
| 12 px | 29 | 27 | 1 | 0 |
| 16 px | 40 | 39 | 16 | 31 |
| 20 px | 30 | 32 | 34 | 34 |
| 28 px | 34 | 33 | 11 | 14 |
| Total /160 | 133 | 131 | 62 | 79 |

The gain came mostly from reduced 16 px images. Leave the feature off by default, especially at 12 px. Try it when a timer will be captured and scaled down.

## Ukrainian and Latin letters

The new capital Ї retains the crossbars of І. The dot diameters changed from 116 × 112 to 120 × 120 units, and the gap grew from 102 to 108 units. The new advance is 488 instead of 458. The foot of lowercase l now extends 10 units further right within its original width. Derived forms reuse that outline.

Each row below covers 16 strings in four sizes and three conditions (clean, JPEG quality 30, Gaussian blur radius 0.9 px). Tesseract reads Ukrainian. Windows OCR en-US reads the Latin words and identifiers.

| Exact matches /192 | 0.011 | 0.012 |
| --- | ---: | ---: |
| Initial Ї, development phrases | 85 | 90 |
| Initial Ї, additional phrases after selection | 106 | 107 |
| English words with lowercase l | 145 | 145 |
| Short codes mixing 1, I and l | 0 | 0 |

The second Ukrainian set gained only one exact match. The effect varies by size. Short ambiguous codes remain unreliable. The longer, wider l tested during development dropped to 138/192 on the word set, so we kept the original advance. Repeating the four-language stress test yielded the same totals as 0.011.

## Reproduce

Use the [Windows OCR setup](ocr.md) and [local Tesseract models](stress-0.011.md). Use Pillow with RAQM for feature selection. Run these commands from the repository root with the 0.011 commit available locally.

```powershell
python src/build.py
python -c "import pathlib, subprocess; p=pathlib.Path('work/base011.ttf'); p.parent.mkdir(exist_ok=True); p.write_bytes(subprocess.check_output(['git','show','431e704:outputs/VydnoPilot-Regular.ttf']))"
python bench/compare.py work/base011.ttf
python bench/compare.py work/base011.ttf --ukr
```

Compare the two CSV files under `work/` with the archived readings. The baseline scripts use the active font and source tree. Historical 0.011 data were collected before the 0.012 changes.
