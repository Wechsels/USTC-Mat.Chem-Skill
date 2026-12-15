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

Apply these target sizes explicitly after filling placeholders.

| Role | Size |
| --- | ---: |
| Cover title | 36 pt |
| Cover subtitle | 24 pt |
| Content title | 32 pt |
| Content body | 28 pt |
| Agenda title | 36 pt |
| Agenda item | 32 pt |
| Section title | 36 pt |
| Section body | 24 pt |

Keep text editable. Do not rasterize titles, body text, tables, or charts.
Apply `Times New Roman` to Latin text and `微软雅黑` to Chinese text. Mixed
Chinese-English runs may use the two fonts within the same paragraph.

## 大教室汇报规范

- 统一使用随包的中国科学技术大学蓝白母版，比例 16∶9，主色 #004DAA。中文微软雅黑，英文、数字和化学式的拉丁字母用 Times New Roman。中英混排分别设置东亚和西文字体。保留原有校名、校徽、蓝带和自动页码。
- 封面与章节标题 36 pt，内容标题 32–36 pt，目录项 32 pt，正文优先 28–32 pt、最低 24 pt，副标题和表格至少 24 pt。图注、轴标、图例优先 20–22 pt，来源 18 pt。除母版页码和正常上下标，所有可见文字不得低于 18 pt。禁用溢出自动缩字，放不下就拆页。
- 一页一个结论，默认一页一张主图。优先用「仅标题」或「图片与标题」，原比例居中放大，主图尽量占可用内容区的三分之二以上。文字页可以无图。只有同条件直接对照才允许两图并排，统一比例尺或标清差异。多面板论文图按讲解顺序拆页，避免将拼图当作一张图。保留坐标、单位、比例尺及必要图例，原图小字另做可编辑标注。
- 每页用一句标题点明看图要回答的问题或结论，正文最多三条短句。图下写作者、年份、图号，备注给 DOI 和所选面板，重绘注明改绘。无原始依据不填数值。把推测和直接观测分开。
- 在选择窗格把独立辅助文本框命名为「图注_描述」「来源_描述」「图例_描述」「坐标_描述」，自建标题用「标题_描述」。其余按正文检查。合稿时沿用同一母版，只保留一份封面和目录，统一编号。逐页缩至屏宽约三分之一检查，若图中关键信息难读则裁取对应面板、重标或拆页。

## Content and Exhibits

- Write titles as the subject of the slide or as a finding supported by the
  slide. Do not use slogans.
- Use one main claim per content slide.
- Write labels, units, legends, and source lines at a readable size.
- Keep charts and tables native and editable.
- Use the primary blue as the main data color and neutral dark/light values for
  axes and structure.
- Put external-data sources in a visible source line and add the DOI in speaker notes.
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
