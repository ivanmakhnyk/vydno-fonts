# OCR sample generator

Use the [build environment](development.md) with Pillow. Generation runs without OCR models. Install FFmpeg with libx264 on PATH for video or all. The other conditions need no codecs beyond Pillow.

```powershell
python bench/local_ocr.py --generate-only --effects all --fonts outputs/VydnoPilot-Regular.ttf outputs/reference/roboto/regular.ttf --out work/gallery
```

Open `work/gallery/samples/index.html` locally. Pick a string, size and preview zoom. Each column represents one family and style. Use distinct face names when comparing multiple files. For the default 28 strings, four sizes and 14 conditions, this command produces 1,568 PNGs per font. The manifest lists the source text, face, size, effect, filename and SHA-256. Settings are in settings.json. Use a fresh output directory for each run. Only files in the manifest belong to that run.

## Conditions

Each condition starts from the same black-on-white line, with four pixels of padding. Sizes default to 12, 16, 20 and 28 px. Effects are independent. JPEG and H.264 outputs are decoded before being saved as lossless PNGs, so all readers receive the same pixels.

| Name | Operation | Option and range |
| --- | --- | --- |
| clean | Original line | --sizes 1–256 |
| dark | White ink on black | |
| color | Yellow on deep blue | |
| scene | White text over a generated skyline with windows, ridges and a gradient | --seed 42 |
| medium | #777777 on white | |
| low | #bfbfbf on white | |
| offset | Shift right by one pixel inside the padding | |
| blur | Gaussian blur | --blur 0.9 (0–20 px) |
| motion | Horizontal five-pixel uniform exposure | |
| gaussian | Add Gaussian luminance noise and clip to 8 bits | --sigma 24 (0–255) |
| impulse | Replace pixels with black or white with equal probability | --impulse 0.035 (0–1) |
| jpeg | JPEG round trip | --quality 30 (1–100) |
| small | Bilinear scaling | --scale 0.6666666666666666 (above 0 through 4) |
| video | H.264, YUV 4:2:0, no B frames | --qp 36 (0–51) |

The seed combines an integer with group, text, size and effect. Font order does not affect randomness. Crops depend on each font's metrics, so different widths can change noise placement. Video batches use one padded frame size per face and text size. Each line starts a three-frame GOP with horizontal offsets 2, 1 and 0. The final decoded frame is cropped back to the original dimensions. Keep the same groups, tool versions and parameters when reproducing hashes. The scene and video are synthetic stress cases.

## Recognition

Use the [local OCR environment](local-ocr.md) for recognition. Default behavior remains three engines on clean samples. Add `--save-images` to keep the gallery. Use `--quick` for one string per group. Select groups with `--groups ukr eng codes timer`. Use `--effects` followed by one or more names, or `all`.

For the optional JS adapter, install [Tesseract.js and language models](stress-0.011.md#reproduce-ocr) including English. The existing [Windows OCR adapter](ocr.md) uses en-US, so limit a five-engine run to English words, codes and timers. Omit windows to include Ukrainian.

```powershell
npm install --prefix work/lang --ignore-scripts tesseract.js@6.0.1 '@tesseract.js-data/eng@1.0.0' '@tesseract.js-data/ukr@1.0.0'
work/ocr/Scripts/python.exe bench/local_ocr.py --engines windows js paddle easy tesseract --effects all --groups eng codes timer --quick --sizes 20 --save-images --out work/ocr-five
```

The runner renders once before starting workers. Windows OCR includes its own text detection. Other adapters work in line recognition mode. Use the effect column in readings.csv for condition-specific analysis. The summary pools selected effects.
