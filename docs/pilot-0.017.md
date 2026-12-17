# Pilot 0.017 · Numbered labels and codes

![Roboto Regular and two versions of Vydno Pilot](ocr-0.017/proof17.png)

Use one feature at a time. For identifiers, `font-feature-settings: "ss02" 1` narrows the undotted zero from 85% to 76% of its original outline width. For labels, `"ss04" 1` retains the 0.016 zero and wider word space, narrows 3 and closes the top of 4. Label digits still advance 614 units. Default text and timers (ss03) are unchanged.

## Paired Tesseract results

[Scorecard](ocr-0.017/scorecard.csv) · [Single-edit errors](ocr-0.017/single-errors.csv) · [Reproduction steps](challenge.md)

Use commit `cb96bcd` for Previous and seed 17002 for all three fonts. Development used seed 17001. The evaluation reshuffles the same numbered labels and timers across conditions and generates another set of codes. It does not test new vocabulary. Each line gets one size (12, 16, 20 or 28 px) and condition (clean, reduced, dark or blurred). Pilot uses task features and Roboto uses defaults. Exact and accepted counts coincide.

| Task | Lines | Roboto | Pilot 0.016 | Pilot 0.017 |
|---|---:|---:|---:|---:|
| Codes | 10,000 | 4,472 | 4,659 | 4,737 |
| Timers | 3,600 | 2,904 | 3,415 | 3,415 |
| Ukrainian labels | 1,000 | 774 | 896 | 925 |
| English labels | 1,000 | 878 | 956 | 956 |
| Total | 15,600 | 9,028 | 9,926 | 10,033 |

At 28 px, Ukrainian matches rose from 222 to 239 of 248 against Roboto's 231. Codes rose from 1,454 to 1,485 of 2,500 against 1,483 for Roboto. Treat that as a tie. Roboto still has fewer character edits (1,343 vs 1,367).

## Trade-offs

Compared with 0.016, codes lost two matches at 12 px with blur and one each at 16 px reduced and 20 px clean. English lost one at 12 px blurred. Ukrainian lost one each at 12 px reduced and 16 px dark. Roboto also wins some individual conditions, including dark codes at 28 px.

On the [short code set](ocr-0.017/readings.csv), EasyOCR fell from 36 to 31 of 96, tying Roboto. PaddleOCR stayed at 62 and Tesseract at 28. The combined score fell from 126 to 121 of 288 against [87 for Roboto](pilot-0.016.md). These are separate checks. Human reading speed, accuracy and fatigue remain unmeasured.
