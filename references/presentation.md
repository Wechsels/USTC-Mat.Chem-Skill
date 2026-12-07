# Presentation Standard

## Visual System

The canonical PowerPoint master defines a USTC blue-and-white academic deck.
The visual hierarchy comes from the master; content authors should not recreate
it with new shapes or a new theme.

| Property | Value |
| --- | --- |
| Canvas | 16:9, 13.333 x 7.5 in |
| Editing coordinates | 1280 x 720 |
| Primary | `#004DAA` |
| Background | `#FFFFFF` |
| Main text on blue | `#FFFFFF` |
| Main text on white | `#004DAA` |
| Latin font | `Times New Roman` |
| Chinese font | `微软雅黑` |

The theme accents resolve to `#004DAA`.

## Layout Family

The master and all 12 named layouts belong to the approved USTC family. In
PowerPoint the master and layouts therefore present 13 layout-family entries:

| Layout | Best use |
| --- | --- |
| 标题幻灯片 | Cover |
| 目录 | Agenda |
| 节标题 | Section transition |
| 标题和内容 | Standard substantive content |
| 两栏内容 | Two equal peer topics |
| 比较 | Side-by-side comparison |
| 仅标题 | Full-width exhibit |
| 空白 | Deliberately custom composition |
| 内容与标题 | Visual-led content |
| 图片与标题 | Picture-led content |
| 标题和竖排文字 | Vertical body text |
| 竖排标题与文本 | Vertical title |

Use the layout's own placeholder geometry and inherited branding. Do not draw a
replacement background or move the logo, bands, title frame, or page number.

## Typography

The point values below correspond to the template's effective sizes:

| Role | Size |
| --- | ---: |
| Cover title | 36 pt |
| Cover subtitle | 20 pt |
| Content title | 28 pt |
| Content body | 18 pt |
| Agenda title | 36 pt |
| Agenda item | 32 pt |
| Section title | 36 pt |
| Section body | 18 pt |

Keep text editable. Do not rasterize titles, body text, tables, or charts.
Apply `Times New Roman` to Latin text and `微软雅黑` to Chinese text. Mixed
Chinese-English runs may use the two fonts within the same paragraph.

## Content and Exhibits

- Write titles as the subject of the slide or as a finding supported by the
  slide. Do not use slogans.
- Use one main claim per content slide.
- Write labels, units, legends, and source lines at a readable size.
- Keep charts and tables native and editable.
- Use the primary blue as the main data color and neutral dark/light values for
  axes and structure.
- Put external-data sources in a visible source line or, when the project
  convention allows, in speaker notes.
- Use consistent chemical notation, SI units, significant figures, and
  reaction arrows.
- Do not use images merely as decoration. Figures must show the material,
  structure, process, measurement, or evidence under discussion.

## Construction Rules

1. Start from a fresh copy of `ustc-template.pptx`.
2. Reuse the master and approved layouts.
3. Fill placeholders instead of drawing over inherited branding.
4. Preserve logo and band positions.
5. Preserve the slide-number field; do not create a manual page number.
6. Enter a date as ordinary text only if the deck needs one.
7. Add slides rather than shrinking below the specified body size.
8. Remove unused content placeholders from a finished slide.
9. Do not create native date placeholders or new recurring footer or header
   elements.

## Required QA

Run:

```powershell
python scripts/validate_pptx_style.py path\to\deck.pptx
```

Then render every slide and verify:

- No text is clipped or overlaps another element.
- Titles, body text, captions, and source lines remain readable.
- The USTC lockup and blue bands are present at their inherited positions.
- Page numbers are correct and appear only where intended.
- Charts, tables, equations, and labels remain editable.
- No purple fill or text color appears.
- No stale date or placeholder prompt remains.
- The final source file and PDF preview represent the same slide count.

## Change Control

A change to the template, layout family, colors, or type hierarchy is a
standard revision. Update the template asset, SHA256, `presentation.json`, this
reference, golden output, and validator expectations together.
