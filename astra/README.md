# Astra Regular

An original orbital display typeface for agenTTF. Use it large: the space
between the ends of the strokes is as important as the strokes themselves.

For desktop use, open **Astra-Regular.ttf** in your system's font installer.
For the web, keep **Astra-Regular.woff2** beside the stylesheet:

```css
@font-face {
  font-family: Astra;
  font-weight: 400;
  font-style: normal;
  font-display: swap;
  src: url("Astra-Regular.woff2") format("woff2");
}
```

Licensed under the SIL Open Font License 1.1. Include [OFL.txt](OFL.txt)
whenever sharing either font. Astra has its own outlines and imports
neither a Codex base nor an icon set.

From the repository root run `uv run --frozen python astra/build.py`
to rebuild the fonts and ZIP in `dist/astra`.
