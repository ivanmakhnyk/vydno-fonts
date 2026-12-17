# Pilot 0.015 · Optional spacing profiles

Default outlines, advances, kerning and substitutions remain as in 0.014. The playground applies the selected profile to Pilot alone. Reset disables it. Use one setting per run of text.

| Setting | Intended use | Positioning in units per em of 1,000 |
| --- | --- | --- |
| ss02 | Mixed codes | Reduce the advance of selected broad characters by 20. Leave narrow stems alone and add 24 between g and 5 for clearance. |
| ss03 | Scaled timers | Add 80 to each digit advance and 80 on either side of the colon. Keep equal digit widths. Allow another 0.48 em for MM:SS. Do not combine with ss01. |
| ss04 | Short labels around 16 px | Add 40 to spaces and nonbreaking spaces. Narrow nonbreaking spaces stay unchanged. |

## OCR

Run in the [local OCR environment](local-ocr.md). Omit --profiles for default spacing. Keep separate folders.

```powershell
python bench/local_ocr.py --profiles --groups codes timer --effects clean small blur dark --out work/profile
python bench/local_ocr.py --profiles --game-lines --engines tesseract --effects clean small blur dark --out work/labels
```

[Baseline](ocr-0.014/standard.csv) and [profile readings](ocr-0.015/run15.csv) use PaddleOCR, EasyOCR and Tesseract at 12, 16, 20 and 28 px. The standard strings informed tuning. Values are exact lines.

| Task | Clean /72 | Small /72 | Blur /72 | Dark /72 | Total /288 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codes | 33 → 31 | 21 → 26 | 29 → 28 | 32 → 34 | 115 → 119 |
| Timers | 51 → 68 | 44 → 55 | 47 → 60 | 49 → 67 | 191 → 250 |

On 12 additional codes and 12 additional timers with the small effect only, [default](ocr-0.015/extra15default.csv) → [profile](ocr-0.015/extra15profile.csv) accuracy was 46 → 49 of 144 codes and 90 → 108 of 144 timers. EasyOCR drove the timer improvement (1 → 20), while PaddleOCR stayed at 48 and Tesseract slipped from 41 to 40. Mixed codes remain difficult, especially zero versus O.

On [40 Ukrainian game labels](ocr-0.015/game15.csv), Tesseract at 16 px improved from 153 to 154 accepted lines out of 160 and from five to four space-only errors. Across all sizes strict matches went from 581 to 582 and accepted matches from 597 to 598 using the Ukrainian rule. At 20 px accepted matches dropped from 159 to 158. Adjusted edits across the set rose from 46 to 56. This is a trade-off, so the profile is optional.

## Participant study

Run `python bench/reading.py` after building the fonts. Open work/reading-study.html locally. Both fonts and notices are embedded. The study compares the three task-specific Pilot settings with default Roboto Regular. It does not isolate a profile's effect from the difference between typefaces.

Use Ukrainian readers who can enter Latin text. Ask each participant to use one device, keyboard, viewing distance and zoom throughout. Give each person a fresh session. The page randomly chooses ABBA or BAAB with hidden font labels, shuffles unique items, and balances tasks and sizes within each block. Each of four blocks has four codes, four timers and four Ukrainian labels. Each task uses 12, 16, 16 and 20 px. Stop if uncomfortable.

Time runs from item display to the hide action. Exact recall is case and space sensitive. Typing time is excluded. Report median correct reading time, exact accuracy and the change in self-rated eye strain (0–10). Timing includes decision and motor latency. Recall adds a memory demand. The short session measures immediate subjective strain only. Exclude trials interrupted by switching tabs. Save one JSON per consenting participant and compare paired participant-level differences by task and size, keeping order groups separate. The page sends no data. Review typed responses before sharing.

Automated browser checks exercised all 48 trials and the export. No human data has been collected.
