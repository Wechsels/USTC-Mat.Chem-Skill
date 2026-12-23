# USTC-Mat.Chem-Skill

中国科学技术大学材料合成化学小组的英文汇报 Skill · **v0.3.0**

[下载安装包](https://github.com/Wechsels/USTC-Mat.Chem-Skill/releases/download/v0.3.0/ustc-matchem-style-v0.3.0.zip) · [科大 PPTX 母版](assets/presentations/ustc-template.pptx) · [九页英文示范稿](assets/examples/mof-on-mof.pptx) · [排版指南](references/presentation.md)

面向大教室的材料化学文献汇报。沿用组内 16∶9 科大蓝白母版。正文取消顶部宽蓝带，用一行蓝色标题、右上校名校徽和细横线，保留底部蓝边。封面、目录和章节延续原设计。英文正文默认 Calibri，可按投影效果调整。

**一页讲清一个科学问题。** 让听众先找到图中的位置，再看到对照和数据，最后理解结论适用的范围。同一页可以并列形貌图、元素图和短表。每个面板都要在讲解中有用。

## 全稿生成样张

[打开可编辑 PPTX](assets/examples/mof-on-mof.pptx) 查看完整英文汇报 *Selective growth of MOFs on MIL-125*。包含 5 张 PowerPoint 原生表格、1 张带嵌入式数据表的可编辑图表，以及逐页英文讲者备注和出处。下方是从该文件在 PowerPoint 中实际导出的九页。

[![MOF-on-MOF 英文示范稿全九页，从研究问题到三条合成路线、结构证据、性能和结论](references/previews/overview.png)](references/previews/overview.png)

点击序号可看 1536 × 864 单页原图。序号按文件顺序排列，封面不显示页码。

| 单页 | 这页怎样讲 | 可以借鉴的排法 |
| --- | --- | --- |
| [01 封面](references/previews/01.png) | 在 MIL-125 上选择性生长 | 题目点明材料与过程，副标题交代课程与文献 |
| [02 研究问题](references/previews/02.png) | 从哪里生长、怎样验证、性能如何 | 用三个问题串起后文 |
| [03 合成路线](references/previews/03.png) | 同一主体上的三条路线 | 左侧流程图，右侧共同条件、操作差异和投料顺序表 |
| [04 形貌与组成](references/previews/04.png) | 如何确定 ZIF-67 的生长位置 | 并排展示不同视角和元素分布，把尺度与图注放在对应图片下方 |
| [05 层状结构](references/previews/05.png) | 如何判断 A 型颗粒的外层 | 示意图与实测元素图上下对应，右侧列出各阶段总厚度 |
| [06 证据的局限](references/previews/06.png) | 哪种 ZIF 构成 B 型外壳 | 左侧列出形貌和衍射的局限，右侧用线扫和元素分布补证 |
| [07 位置与尺寸](references/previews/07.png) | C 型颗粒的面与角有何差异 | 尺寸按位置对齐，投料比和局部组成分开写 |
| [08 性能比较](references/previews/08.png) | 五分钟时各样品去除了多少染料 | 柱图读差异，条件表核对可比性，突出百分点差值及比较范围 |
| [09 结论](references/previews/09.png) | 哪些证据区分三种结构 | 用三行对照表回答开场问题，再提出待验证的对照实验 |

这份样稿用于学习排法。换论文时，依据新材料重新选图、组织问题并核对数值。页数、栏宽、面板数量和字号都可随内容调整。没有对应证据的地方，收窄结论或标明待核实。

## 安装与使用

1. 下载 [v0.3.0 安装包](https://github.com/Wechsels/USTC-Mat.Chem-Skill/releases/download/v0.3.0/ustc-matchem-style-v0.3.0.zip)，解压到 `~/.codex/skills/`。Windows 下通常是 `%USERPROFILE%\.codex\skills\`。确认入口为 `~/.codex/skills/ustc-matchem-style/SKILL.md`，然后开启新会话。旧版如有自行修改，请先备份。
2. 将论文、原图、实验记录或已有分稿交给 Agent，说明时长、负责章节和听众。技能默认生成英文投影片。需要中文讲稿时一并说明。
3. 让 Agent 先看样张和[按问题选版](references/presentation.md#按问题选版)，再在母版副本上制作。多位组员分别生成时，保留相同的样品名、单位和颜色约定。

也可以直接克隆到新的技能目录。

```powershell
git clone https://github.com/Wechsels/USTC-Mat.Chem-Skill.git "$HOME/.codex/skills/ustc-matchem-style"
```

其他支持本地技能的 Agent 可以读取整个解压目录，入口为 [SKILL.md](SKILL.md)。只支持附件时，附上技能说明、排版指南、[机器规范](standards/presentation.json)、母版、示范稿及相关单页图片。

### 发给组员的提示词

> 使用 $ustc-matchem-style，根据我提供的论文和图表，完成约 [时长] 分钟的英文材料合成化学汇报，负责 [章节]。先看随包样稿，再用组内母版排版。每页围绕一个问题，让主图、关键条件、对照数据和解释互相对应。注明面板与来源，区分实测结果和推断，备注写指图提示。生成可编辑 PPTX，逐页渲染检查，并列出尚待核实的信息。

### 合稿与页码

模板、母版和 12 个版式均无自动页码。各分稿可以先留空。合稿 Agent 在顺序确定后逐页添加独立的普通文本框，封面不标，其后从 1 连排，默认右下角 14 pt 蓝字。换序或删页后要重新核对。位置和特殊版式处理见[合稿与检查](references/presentation.md#合稿与检查)。

## 检查文件

在技能根目录使用 Python 3.10 或更高版本。脚本仅依赖标准库。

```powershell
python -X utf8 scripts/validate_pptx_style.py --verify-template
python -X utf8 scripts/validate_pptx_style.py assets/examples/mof-on-mof.pptx
python -X utf8 scripts/validate_pptx_style.py "小组汇报.pptx"
python -X utf8 -m unittest discover -s tests -v
```

将第三条的路径替换为实际文件。检查项包括画布、版式、主题、自动页码和日期占位符、对象越界、显式字号及段落默认字号。多张图可以共同证明一个判断。出现来源提示时，核对图片和表格的实际出处。单页采用其他英文字体时注意放映电脑是否安装。

脚本无法判断科学论证、图内小字、字体替换、全部继承样式及实际遮挡。请按[字号与颜色](references/presentation.md#字号与颜色)复核，在放映尺寸检查图例、比例尺、化学式、最后一行表格和页码。没有 Python 时逐页手查。

## 示范稿来源

Chao Liu et al. [Ternary MOF-on-MOF heterostructures with controllable architectural and compositional complexity via multiple selective assembly](https://doi.org/10.1038/s41467-020-18776-z). *Nature Communications* **11**, 4971 (2020). © The Author(s) 2020. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

示范稿和预览选取论文 Fig. 1、Fig. 2b,c,g、Fig. 3a,h、Fig. 4c–e 和 Fig. 5b,c,f。原图按面板裁取、等比缩放并重排，保留相关比例尺，另写英文讲解和图注。数据表及柱状图根据正文和方法部分整理。第 08 页将原文的完全去除绘为 100%，备注列明换算及比较范围。文献许可适用于相应论文素材，校名校徽另遵循校方使用要求。

仓库只收录组内模板、生成示范稿、预览和技能文件，不含课堂参考照片。
