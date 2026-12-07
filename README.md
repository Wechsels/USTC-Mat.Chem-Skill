# USTC-Mat.Chem-Skill

中国科学技术大学材料合成化学课程与小组作业的统一演示风格 Skill。

当前 `v0.1.0` 已包含：

- USTC 官方风格 PPT 母版 `assets/presentations/ustc-template.pptx`
- 完整 USTC 版式族：12 个命名版式 + 1 个母版
- 机器可读的视觉规范 `standards/presentation.json`
- 面向 AI 的版式、内容和检查规则
- PPTX 结构与视觉约束校验脚本

## 安装

```powershell
$skills = if ($env:CODEX_HOME) {
  Join-Path $env:CODEX_HOME "skills"
} else {
  Join-Path $env:USERPROFILE ".codex\skills"
}
git clone https://github.com/Wechsels/USTC-Mat.Chem-Skill.git (Join-Path $skills "ustc-matchem-style")
```

## 使用

在 Codex 中调用：

```text
$ustc-matchem-style
```

也可直接读取 `SKILL.md` 和 `references/presentation.md`，让其他 AI 按同一套模板工作。

## 校验

```powershell
python scripts/validate_pptx_style.py --verify-template
python scripts/validate_pptx_style.py path\to\deck.pptx
python -m unittest discover -s tests -v
```

模板统一使用 `Times New Roman` 西文字体、`微软雅黑` 中文字体、`#004DAA` 主题色，并从母版和全部版式中移除日期占位符。

校验脚本检查画布比例、版式名称、主题色、字体、禁用颜色、日期占位符、越界元素和静态日期。渲染后的人工检查仍不可省略。

## 版本边界

`v0.1.0` 只定义 PPT 标准，尚不包含 DOCX 统一模板。模板、颜色、版式或字号发生变化时，应同时更新资产哈希、规范、说明、校验器和基准输出。
