---
name: ustc-matchem-style
description: Create, revise, and validate USTC Materials Synthesis Chemistry presentations with the canonical USTC PPTX master, approved layouts, typography, and visual QA; use only when a deck must follow this course or group standard, not when another required template takes precedence.
metadata:
  short-description: USTC materials chemistry presentation style
---

# USTC Materials Chemistry Presentation Style

Use the canonical PPTX master and its fixed visual system for USTC Materials
Synthesis Chemistry course reports, group assignments, literature briefings,
and project updates.

## Scope

Version 0.1 covers presentations only. It does not define a DOCX standard yet.
If a user asks for an unrelated deck or supplies a conflicting required
template, follow that user-supplied design instead of this skill.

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
