# Pilot 0.016 · Paired comparison with Roboto Regular

![Roboto, Pilot 0.015 and Pilot 0.016 side by side](ocr-0.016/proof16.png)

The default font retains the dotted zero and all previous advances. Use one profile at a time.

- **ss02** uses a narrower zero without a dot for codes, with the previous code spacing.
- **ss03** retains the 0.015 timer spacing and dotted zero. A larger colon lost 45 of 3,600 timer matches in development.
- **ss04** uses the narrow zero for numbered labels and increases the word space and nonbreaking space from 320 to 480 units. The narrow nonbreaking space is unchanged. Check available width and wrapping before using this for long text.

## Final Tesseract comparison

[Reproduce the challenge](challenge.md) · [Scorecard](ocr-0.016/scorecard.csv) · [Single-edit errors](ocr-0.016/single-errors.csv)

Seed 16041, matched strings, original sizes 12, 16, 20 and 28 px, clean, reduced, dark and blurred inputs. Each string appears at one size and condition per run. Pilot uses the relevant profile. Roboto uses default features. Both Pilot versions use their own shipped profile definitions. Strict and accepted counts coincide in this run.

| Task | Samples | Roboto | Pilot 0.015 | Pilot 0.016 |
| --- | ---: | ---: | ---: | ---: |
| Generated codes | 10,000 | 4,443 | 4,595 | 4,699 |
| MM:SS timers | 3,600 | 2,911 | 3,421 | 3,421 |
| Ukrainian labels | 1,000 | 779 | 868 | 905 |
| English labels | 1,000 | 882 | 942 | 958 |
| Total | 15,600 | 9,015 | 9,826 | 9,983 |

This mix weights codes heavily. The labels use repeated templates, and earlier experiments used the same timer vocabulary and label templates. This run changes sample assignments and generates a new code list. The four task totals pass the regression check against 0.015. At 28 px Pilot still trails Roboto for codes (1,498 vs 1,504 of 2,500) and Ukrainian labels (223 vs 231 of 248). Both fonts read all 248 English labels at 28 px. Review the CSV before drawing conclusions about individual conditions.

## Smaller checks

- [Three engines](ocr-0.016/final16.csv) on the familiar 288 examples per task yielded 126 exact codes vs 87 in Roboto and 250 timers vs 178. EasyOCR code matches rose from 29 to 36 of 96, ahead of Roboto at 31. Tesseract code edits increased from 141 to 143 against 0.015.
- [Additional reduced samples](ocr-0.016/extra16profile.csv) yielded 50 vs 39 exact codes and 108 vs 83 timers out of 144. PaddleOCR was perfect on timers in both fonts.
- [Ukrainian game lines](ocr-0.016/words16.csv) reached 612 accepted Tesseract readings vs 563 for Roboto out of 640. At 16 px both reached 157 of 160 with zero space-only mismatches. Under blur Pilot reached 150 vs 145 of 160.
- [Short language samples](ocr-0.016/lang16.csv) remain weaker on PaddleOCR. English yielded 94 vs 96 of 96, Ukrainian 138 vs 142 of 160. The Ukrainian score also falls below the 141 accepted with 0.014 default spacing. These familiar tests informed design decisions. Only Ukrainian scoring accepts same-case г/ґ substitutions.

The [offline reading study](pilot-0.015.md#participant-study) now embeds the 0.016 build. Browser automation checked the interaction and download. Human speed, accuracy and eye strain remain unmeasured.
