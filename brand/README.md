# script'd brand

The student chose the logo on 13 Nov 2026 (decision D-11): "script'd" signed in navy ink across three ruled lines, with a pen swash.
Design canvas: claude.ai artifact "script'd logo" (Primary board).

| File | Use |
|---|---|
| `script-d-logo.svg` / `.png` | Main logo: signature across three ruled lines, transparent background |
| `script-d-logo-on-paper.svg` / `.png` | Full design on notebook paper (cover pages, slides) |
| `script-d-logo-white.svg` | Main logo for dark backgrounds |
| `script-d-wordmark.svg` / `.png`, `-white.svg` | Signature without the rules, for small sizes and the app header |
| `script-d-icon.svg` / `.png`, `favicon-32.png` | App icon and favicon ("s'd") |
| `header-logo.png` | Logo used in document headers |
| `brand_docx.py` | Script that adds the letterhead (logo header, page-numbered footer) to any .docx |

Colours: ink `#1B2A4A`, paper `#FBFAF6`, rules `#BFD1E6`, margin line `#E3A3A3`.
Font: Mrs Saint Delafield (SIL Open Font Licence, `FONT-LICENSE-OFL.txt`), converted to outlines, so the SVGs need no font installed.

## Branding a document
```
pandoc docs/<file>.md -o /tmp/<file>.docx            # or start from an existing .docx
python3 brand/brand_docx.py /tmp/<file>.docx docs/<file>.docx "Progress update #1"
soffice --headless --convert-to pdf --outdir docs docs/<file>.docx
```
