# Pernato

![Pernato Black Italic specimen](assets/specimen.png)

**Pernato** is an open-source, bold italic display typeface built for assertive headlines, titles and brand accents. It is a customized derivative of [Libre Franklin](https://github.com/googlefonts/Libre-Franklin), with sharpened terminals, compact uppercase proportions, and refined optical spacing.

The initial release includes one static style, **Black Italic (900)**, with 918 mapped Unicode characters, extended Latin coverage (including Brazilian Portuguese), numerals, punctuation and the inherited OpenType features.

## Download

| Format | File | Use |
|---|---|---|
| WOFF2 | [Pernato-BlackItalic.woff2](fonts/Pernato-BlackItalic.woff2?raw=true) | Web |
| TTF | [Pernato-BlackItalic.ttf](fonts/Pernato-BlackItalic.ttf?raw=true) | Desktop and design applications |

Open [the specimen](specimen.html) locally after cloning or downloading this repository.

## Use on the web

Self-host the WOFF2 file and add the following CSS, adjusting the path to your project:

```css
@font-face {
  font-family: 'Pernato';
  src: url('/fonts/Pernato-BlackItalic.woff2') format('woff2');
  font-weight: 900;
  font-style: italic;
  font-display: swap;
}

h1 {
  font-family: 'Pernato', sans-serif;
  font-weight: 900;
  font-style: italic;
}
```

The font files already contain the italic drawing; avoid applying an additional skew transform. Use it for display text and pair it with a more neutral typeface for long passages.

## Build

The repository contains the original, unmodified OFL-licensed upstream variable font and the two reproducible outline-refinement scripts.

```sh
python -m pip install -r sources/requirements.txt
python sources/build.py 'sources/upstream/LibreFranklin-Italic[wght].ttf' build
python sources/refine.py build/Pernato-BlackItalic.ttf fonts
```

The build starts with the 900-weight italic instance, adjusts outline weight and x-height, and refines terminals, widths and spacing. The TTF and WOFF2 are generated from the same final geometry.

## Credits and license

Pernato is licensed under the [SIL Open Font License 1.1](OFL.txt), which permits use, modification, redistribution and commercial use subject to its terms.

- Original typeface: **Libre Franklin**, copyright 2020 The Libre Franklin Project Authors. Original designers: Pablo Impallari, Rodrigo Fuenzalida and Nhung Nguyen.
- Modified family: **Pernato**, copyright 2026 The Pernato Project Authors.
- Upstream project: [Libre Franklin](https://github.com/googlefonts/Libre-Franklin).
- The upstream variable font was obtained from the [Google Fonts distribution](https://github.com/google/fonts/tree/main/ofl/librefranklin). Its SHA-256 is recorded in [sources/upstream/SHA256SUMS](sources/upstream/SHA256SUMS).

Keep the original copyright notices and OFL license when redistributing font files. No proprietary font files are included.
