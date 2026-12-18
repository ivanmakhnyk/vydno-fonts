# Vydno

Vydno is a typeface for interfaces and games. It explores two questions. Can a player read a changing score at a glance? Can OCR and vision models recover that same score from a screenshot? We evaluate these goals separately.

**[Try the font playground](https://ivanmakhnyk.github.io/vydno-fonts/)** · [Browse glyphs](https://ivanmakhnyk.github.io/vydno-fonts/glyphs.html) · [Download TTF](https://ivanmakhnyk.github.io/vydno-fonts/VydnoPilot-Regular.ttf) · [Download WOFF2](https://ivanmakhnyk.github.io/vydno-fonts/VydnoPilot-Regular.woff2)

## Vydno 0.050 family preview

[Download all fonts (ZIP)](https://github.com/ivanmakhnyk/vydno-fonts/releases/download/v0.050/Vydno-All-0.050.zip) · [Browse releases](https://github.com/ivanmakhnyk/vydno-fonts/releases)

[View all styles and test results](docs/family-050.md) · [Download TTF and WOFF2](outputs/family)

Choose [Sans](outputs/family/Sans) for reading, [UI](outputs/family/UI) for compact controls, [HUD](outputs/family/HUD) for game overlays or [Mono](outputs/family/Mono) for aligned code and data. Each includes Regular, Medium, SemiBold, Bold and a continuous weight range from 400 to 700. Sans and Mono also include italics across the same range.

```css
@font-face {
  font-family: "Vydno UI";
  src: url("family/UI/VydnoUI-Variable.woff2") format("woff2");
  font-weight: 400 700;
}
button { font: 550 16px/1.3 "Vydno UI", sans-serif; }
```

## Pilot 0.017 reference

The [optional spacing profiles](docs/pilot-0.017.md) target mixed identifiers, scaled timers and short labels. Enable one at a time in the playground or with CSS, for example `font-feature-settings: "ss03" 1` for timers. The default spacing remains unchanged.

Pilot Regular covers 798 Unicode code points. It includes Ukrainian, English, Polish, printable ASCII, all of Latin-1 Supplement and Latin Extended-A, and additional letters such as ẞ. The complete Box Drawing and Block Elements ranges sit alongside selected interface icons, keyboard symbols, game pieces, and mathematical notation.

[Check your text](https://ivanmakhnyk.github.io/vydno-fonts/glyphs.html) for missing characters, filter by language, or look up a code point such as `U+0407`. The catalog lists precomposed letters. Use NFC text for accented characters and keep a fallback font for characters outside this set.

| Try this | Sample | What to look for |
| --- | --- | --- |
| Countdown | `01:00` → `00:59` | All digits have the same width, so the timer stays in place. |
| Game HUD | `HP 87/100` | Check whether the slash stays visible at small sizes. |
| Look-alikes | `0Oo 1Ilі 8B` | Compare the dotted zero, capital O, and lowercase o. |
| Letter pairs | `АаБбВвГгДдЖжЗзІі` | Compare upper- and lowercase strokes without switching fonts. |
| Polish | `Zażółć gęślą jaźń` | Check accents and ogoneks. |
| Symbols | `₴ € $ £ № × ÷ ± ≠ ≤ ≥ ↔ →` | Check operators and arrows at small sizes. |
| Western Latin | `Straße, cœur, smørrebrød, Þingvellir` | Compare strokes and accents across languages. |
| Keyboard and games | `⌘ ⇧ ⏎ ⚙ ⚡ ♞ ♕ ♥` | Check silhouettes at icon size. |
| Math | `∑ ∫ ∮ √ ∞ π x² + y₂` | Check indices and Greek variables in plain text. |
| Ukrainian labels | `Видно  Час  Рахунок` | See the Cyrillic outlines at interface sizes. |

The [playground](https://ivanmakhnyk.github.io/vydno-fonts/) shows Roboto directly below Vydno as a reference for UI text. Compare compact labels with Roboto Condensed and fixed-width text with Roboto Mono or IBM Plex Mono. Inter and PT Sans are also available.

Select **Timer** and toggle **Vydno timer spacing** to add 0.04 em on both sides of each colon. Try it at 16 px when a screenshot will be reduced. The default works better in some sizes. Use **Ukrainian dots** to compare `ІЇ ії`.

Select **Operators** and toggle **Code ligatures** to compare 21 operator sequences such as `!=`, `===`, and `<->`. These optional forms preserve the original text and width. On the web, enable them with `font-variant-ligatures: discretionary-ligatures`.

For joined frames like `╔═╦═╗`, use zero letter spacing and a line height of 1.15. Box and block characters share the width of the digits. Ordinary text remains proportional.

Drag the grip on a row or in the font list to reorder it. With a grip focused, use the up and down arrow keys. Reset restores the default order and settings.

Try bold, italic, and underline together or separately. Reference fonts use their original static or variable styles. Vydno Pilot has only a Regular face, so the browser simulates its bold and italic previews. The row flags these simulations.

In the [specimen](https://ivanmakhnyk.github.io/vydno-fonts/Vydno.html), select any combination of comparison fonts and edit the Vydno line to update them together. The embedded Pilot works offline. For the six comparison families, keep the reference directory beside the HTML file or use the hosted page.

Adjust size, spacing, and background together. Each row flags unsupported characters. Some Latin and Cyrillic letters share outlines, so identical pixels alone cannot identify the script.

## Use it in a project

**Desktop and games.** Install the TTF to use Vydno Pilot Regular in a design tool, or import it as a font asset in your game engine. Assign it to a fixed-length timer or score. Try the [live timer](https://ivanmakhnyk.github.io/vydno-fonts/Vydno.html#hud) to see the digits change.

**Web.** Save the WOFF2 and [OFL.txt](outputs/OFL.txt) in a `fonts/` folder next to your HTML file. Add this example to the page.

```html
<style>
  @font-face {
    font-family: "Vydno Pilot";
    src: url("./fonts/VydnoPilot-Regular.woff2") format("woff2");
    font-weight: 400;
    font-display: swap;
  }
  .timer {
    font: 400 16px/1.2 "Vydno Pilot", sans-serif;
    font-feature-settings: "ss01" 1; /* Optional timer spacing */
  }
</style>
<span class="timer" role="timer">01:18</span>
```

## License

You can use Vydno in free and commercial projects under the **SIL Open Font License 1.1**. Keep the license and copyright notice with redistributed fonts. You may sell a game that includes Vydno, but you may not sell the font on its own.

[License guide and font credits](docs/license.md) · [Full license](OFL.txt)

## For developers

[Build, test, and publish](docs/development.md) · [Glyph geometry](docs/geometry.md) · [Local OCR comparison](docs/local-ocr.md) · [Pilot 0.014 results](docs/pilot-0.014.md) · [Roadmap](docs/development.md#roadmap)
