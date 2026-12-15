---
name: ustc-matchem-style
description: 中国科大材料合成化学小组汇报 PPT 制作、合稿与检查。Create, revise, and validate USTC Materials Synthesis Chemistry presentations with the canonical USTC PPTX master, approved layouts, typography, and visual QA; use only when a deck must follow this course or group standard, not when another required template takes precedence.
metadata:
  short-description: USTC materials chemistry presentation style
---

# USTC Materials Chemistry Presentation Style

Use the canonical PPTX master and its fixed visual system for USTC Materials
Synthesis Chemistry course reports, group assignments, literature briefings,
and project updates.

## Scope

Version 0.2 covers presentations only. It does not define a DOCX standard yet.
If a user asks for an unrelated deck or supplies a conflicting required
template, follow that user-supplied design instead of this skill.

## 大教室汇报规范

- 统一使用随包的中国科学技术大学蓝白母版，比例 16∶9，主色 #004DAA。中文微软雅黑，英文、数字和化学式的拉丁字母用 Times New Roman。中英混排分别设置东亚和西文字体。保留原有校名、校徽、蓝带和自动页码。
- 封面与章节标题 36 pt，内容标题 32–36 pt，目录项 32 pt，正文优先 28–32 pt、最低 24 pt，副标题和表格至少 24 pt。图注、轴标、图例优先 20–22 pt，来源 18 pt。除母版页码和正常上下标，所有可见文字不得低于 18 pt。禁用溢出自动缩字，放不下就拆页。
- 一页一个结论，默认一页一张主图。优先用「仅标题」或「图片与标题」，原比例居中放大，主图尽量占可用内容区的三分之二以上。文字页可以无图。只有同条件直接对照才允许两图并排，统一比例尺或标清差异。多面板论文图按讲解顺序拆页，避免将拼图当作一张图。保留坐标、单位、比例尺及必要图例，原图小字另做可编辑标注。
- 每页用一句标题点明看图要回答的问题或结论，正文最多三条短句。图下写作者、年份、图号，备注给 DOI 和所选面板，重绘注明改绘。无原始依据不填数值。把推测和直接观测分开。
- 在选择窗格把独立辅助文本框命名为「图注_描述」「来源_描述」「图例_描述」「坐标_描述」，自建标题用「标题_描述」。其余按正文检查。合稿时沿用同一母版，只保留一份封面和目录，统一编号。逐页缩至屏宽约三分之一检查，若图中关键信息难读则裁取对应面板、重标或拆页。

## Required Context

Before creating or revising a deck, read:

- [standards/presentation.json](standards/presentation.json) for the machine-readable style contract.
- [references/presentation.md](references/presentation.md) for layout, content, and QA rules.

The canonical template is
[assets/presentations/ustc-template.pptx](assets/presentations/ustc-template.pptx).
Its expected SHA256 is stored in
[assets/presentations/ustc-template.sha256](assets/presentations/ustc-template.sha256).

## Workflow

1. Verify the bundled template with
   `python scripts/validate_pptx_style.py --verify-template`.
2. Copy the canonical template to a new output path. Never edit the asset in
   place and never overwrite an existing user deck unless explicitly requested.
3. The full USTC layout family is approved. Select the layout that fits the
   content, including the two-column, comparison, picture, title-only, and
   vertical-text layouts.
4. Fill existing placeholders and inherited branding. Do not recreate the USTC
   logo, blue bands, title frame, or page-number furniture.
5. Split content across additional slides when it does not fit. Do not reduce
   body text below the specified size or add a custom layout.
6. Put a date in ordinary cover or footer text when needed. Do not add a native
   PowerPoint date placeholder; the master and all layouts have had it removed.
7. Keep charts, tables, equations, images, captions, and source lines editable
   where the presentation tool supports it.
8. Render every slide and inspect the saved deck for overflow, clipping,
   overlap, missing symbols, and layout drift.
9. Run `python scripts/validate_pptx_style.py <deck.pptx>` and fix all errors
   before delivery.

## Hard Constraints

- Canvas: `16:9`, `13.333 x 7.5 in` (`1280 x 720` editing units).
- Primary blue: `#004DAA`.
- Use `Times New Roman` for Latin text and `微软雅黑` for Chinese text.
- Use `#004DAA` for the theme accents.
- Do not add native `dateTime` placeholders.
- Do not add gradients, decorative shadows, extra logos, stock imagery, or new
  recurring furniture.
- Keep all visible claims and data faithful to the supplied sources.

## Delivery

Return the final `.pptx`. When requested or required by the presentation
workflow, also provide a rendered PDF preview. Report unresolved content issues
and validation warnings; do not claim visual review from an automated check
alone.
