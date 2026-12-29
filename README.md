# Pernato

![Pernato family specimen](assets/specimen.png)

**Pernato** is an open-source, heavy display typeface built for assertive headlines, titles and brand accents. It is a customized derivative of [Libre Franklin](https://github.com/googlefonts/Libre-Franklin), with sharpened terminals, compact uppercase proportions, and refined optical spacing.

The family includes four static styles: ExtraBold (800) and Black (900), each in upright and italic. Every style has 918 mapped Unicode characters, extended Latin coverage (including Brazilian Portuguese), numerals, punctuation and inherited OpenType features. The upright styles are drawn from the upright upstream font rather than mechanically unslanting the italic. All four styles share the same 1.5 internal version and are built with the same refinement pipeline. The 1.3 update introduces a straight diagonal on 7, firmer 6/9 forms, and subtly squared bowls while preserving all advance widths. See [the numeral comparison](assets/numeral-refinement.png). Version 1.4 adds optical kerning for tight numeric pairs without changing the outlines or nominal glyph advances. See [the tracking comparison](assets/numeric-kerning.png). Version 1.5 narrows the entire family horizontally by approximately 2.82%, including advances and kerning, without changing vertical metrics. See [the width comparison](assets/width-comparison.png).

## Download

| Style | Weight | WOFF2 (web) | TTF (desktop) |
|---|---:|---|---|
| ExtraBold | 800 | [WOFF2](fonts/Pernato-ExtraBold.woff2?raw=true) | [TTF](fonts/Pernato-ExtraBold.ttf?raw=true) |
| ExtraBold Italic | 800 | [WOFF2](fonts/Pernato-ExtraBoldItalic.woff2?raw=true) | [TTF](fonts/Pernato-ExtraBoldItalic.ttf?raw=true) |
| Black | 900 | [WOFF2](fonts/Pernato-Black.woff2?raw=true) | [TTF](fonts/Pernato-Black.ttf?raw=true) |
| Black Italic | 900 | [WOFF2](fonts/Pernato-BlackItalic.woff2?raw=true) | [TTF](fonts/Pernato-BlackItalic.ttf?raw=true) |

Open [the specimen](specimen.html) locally after cloning or downloading this repository.

## Use on the web

Self-host the WOFF2 file and add the following CSS, adjusting the path to your project:

```css
/* Use the four @font-face declarations in pernato.css. */
@import url('./pernato.css');

h1 {
  font-family: 'Pernato', sans-serif;
  font-weight: 900; /* or 800 */
  font-style: normal; /* or italic */
  font-synthesis: none;
  font-kerning: normal;
}
```

For large numbers, start with `letter-spacing: 0` or `-0.01em`. More negative tracking can cause tight pairs to touch.

The italic font files contain the italic drawing; avoid applying an additional skew transform. Use the family for display text and pair it with a neutral typeface for long passages.

## Build

The repository contains the original, unmodified OFL-licensed upstream variable fonts and the five reproducible build and refinement scripts.

```sh
python -m pip install -r sources/requirements.txt
python sources/build.py 'sources/upstream/LibreFranklin[wght].ttf' build 800
python sources/build.py 'sources/upstream/LibreFranklin-Italic[wght].ttf' build 800
python sources/build.py 'sources/upstream/LibreFranklin[wght].ttf' build 900
python sources/build.py 'sources/upstream/LibreFranklin-Italic[wght].ttf' build 900
for style in ExtraBold ExtraBoldItalic Black BlackItalic; do
  python sources/refine.py "build/Pernato-${style}.ttf" build/refined
  python sources/angular.py "build/refined/Pernato-${style}.ttf" build/angular
  python sources/numeric_kerning.py "build/angular/Pernato-${style}.ttf" build/kerned
  python sources/width.py "build/kerned/Pernato-${style}.ttf" fonts
done
```

Each build starts with the matching weight and posture of the upstream font, adjusts outline weight and x-height, and refines terminals, widths, spacing and numeral geometry. The TTF and WOFF2 are generated from the same final geometry.

## Credits and license

Pernato is licensed under the [SIL Open Font License 1.1](OFL.txt), which permits use, modification, redistribution and commercial use subject to its terms.

- Original typeface: **Libre Franklin**, copyright 2020 The Libre Franklin Project Authors. Original designers: Pablo Impallari, Rodrigo Fuenzalida and Nhung Nguyen.
- Modified family: **Pernato**, copyright 2026 The Pernato Project Authors.
- Upstream project: [Libre Franklin](https://github.com/googlefonts/Libre-Franklin).
- The upstream variable fonts were obtained from the [Google Fonts distribution](https://github.com/google/fonts/tree/main/ofl/librefranklin). Their SHA-256 hashes are recorded in [sources/upstream/SHA256SUMS](sources/upstream/SHA256SUMS).

Keep the original copyright notices and OFL license when redistributing font files. No proprietary font files are included.
