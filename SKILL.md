---
name: ustc-matchem-style
description: 中国科大材料合成化学小组 PPT 制作、改稿、合稿与检查。Use for USTC Materials Synthesis Chemistry talks and literature reports that follow the group template, including English scientific slides with figures, evidence tables and speaker notes.
metadata:
  short-description: USTC materials chemistry presentations
---

# 科大材料合成化学小组汇报

默认做英文投影片，面向大教室里的材料化学教师和同学。用户指定稿件语言、讲稿语言、时长、页数或其他必须使用的模板时，按用户要求处理。本技能只定义 PPT。

## 动手前先看样张

- 从技能根目录读取 [排版和读图方法](references/presentation.md) 和 [机器规范](standards/presentation.json)。先看 [九页总览](references/previews/overview.png)，再打开最接近本次内容的 **单页大图**。例如 [工艺比较](references/previews/03.png)、[原理与数据](references/previews/05.png)、[局限与补证](references/previews/06.png)、[定量结果](references/previews/08.png)。
- [完整英文示范稿](assets/examples/mof-on-mof.pptx) 可查看对象位置、原生表格、图表数据和演讲备注。学习图与文字怎样互相解释。按当前材料选择版式和篇幅，勿把示范稿当背景图，引用相同研究时先回原文核对数据。
- 在新路径上使用 [四页空白母版](assets/presentations/ustc-template.pptx) 的副本。保留 16∶9、科大蓝 `#004DAA` 和 12 个原有版式。正文用白底蓝标题、右上校名校徽、细横线和底部蓝边。直接使用母版，不再叠加顶部色带、校徽或新页脚。封面、目录和章节沿用各自的原有设计。编辑旧稿先保留原件。

## 让观众跟得上

1. **先理顺问题。** 在工作稿里给每页写一句问题或判断，记下听众要看的图中位置、可核对的数值或对照、证据能支持到哪一步，以及下一页为什么接着讲。只需内部规划，不必等用户确认大纲。
2. **让图决定布局。** 一页讲清一个问题。同一问题可用主图、局部证据和短表共同回答。主图负责展示现象，旁边的文字点出差异，条件或短表给出精确值。优先用「仅标题」自由排正文。按[选版表](references/presentation.md#按问题选版)切换左右关系，宽图可上下排。去掉某个面板若完全不影响理解，就删掉它。
3. **写成能讲的英文。** 正文标题尽量一行，包含具体对象。用短句点明看哪一列、哪段曲线、哪个晶面或哪组对照。重要数据与样品、单位、条件相邻。标题已给结论时，把下面的空间用于证据。用一两句备注引导指图、说明限定或过渡，避免在页面上铺满讲稿。
4. **从原文取证。** 核对正文、方法、图例、面板字母和比例尺。保留原图纵横比与科学色义，裁掉无关页边和文字。关键信息太小就取相关面板放大或加可编辑标注。使用可编辑标题、公式、表格和有底表的数值图。页内给简短出处，备注给 DOI 或可追溯来源、面板和换算。标清改绘、估读和作者假说。缺少证据时收窄结论，不补造数据。
5. **跟随投影效果调字。** 正文页从 Calibri 或清晰的同类字体起排，英文与数字保持一致，中文用微软雅黑。通过字重、对齐和间距分层。蓝色提示读图位置，深色写解释，必要时只突出一个关键差异。按[角色字号](references/presentation.md#字号与颜色)复查，先删重复、重排或拆页，关闭自动缩字。
6. **合稿定序再排页码。** 模板没有自动页码。分稿尚未定序时先留空。保留一份封面、按需保留目录，清掉模板占位页和各分稿的旧编号。按最终顺序用独立普通文本框排页码，封面不编号，其后从 1 连排。调整顺序后重新核对，具体位置见[合稿规范](references/presentation.md#合稿与检查)。不插入自动页码字段或日期占位符。

## 交付

在技能目录运行 `python scripts/validate_pptx_style.py --verify-template` 校验母版，成稿运行 `python scripts/validate_pptx_style.py "成稿.pptx"`。修复错误，逐条判断警告。没有 Python 时按参考文档手查并说明检查范围。

用实际保存的文件逐页渲染。缩略图看第一眼的重点和跨页节奏，放映尺寸读最小的关键标注、检查表格末行、化学式、对齐和页码。能否顺着图讲清每个结论，需要实际看图判断。交付可编辑 PPTX，按需附预览，说明未核实的资料和显示风险。
