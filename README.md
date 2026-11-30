# zhuanti-paper-maker

把多套历年期末试卷（PDF）按考点拆成「专题训练」资料：每个专题出 **题目** / **答案** 两份 PDF，可选一份考点考频与题型统计 PDF。

- 题干一律 LaTeX 文字化，电路图/示意图单独重裁（不含题干行、不含得分框）
- 题号与答案逐条对齐，多页解答的续页不占号，孤儿解答移文末附录
- 同专题去重：来源标签 + 题干文本 + 配图墨迹三重比对

## 目录

```
SKILL.md                          工作流（目录约定 / 7 步流程 / 交付自查）
references/latex-template.md      完整 ctex 模板、宏定义、编译与命名规范
references/pitfalls.md            踩坑清单（裁图残迹、自动扩边失效、续页编号、去重误判）
scripts/page_layout.py            导出单页排版数据（文字行 / 矢量图 / 内嵌图 bbox）
scripts/crop_figure.py            按矩形裁图，自动白化题干与边缘彩色标记
scripts/build_items.py            把截图条目批量改写成「文字题干 + 独立图」
scripts/check_pairs.py            题/答条目数与标签对齐检查
```

## 安装

放到 agent 的 skills 目录，例如：

```
~/.doubao/agent_mode/workspace/.user_skills/zhuanti-paper-maker/
```

依赖：Python 3 + `pymupdf`、`numpy`、`pillow`；编译需 TeX Live（`xelatex`，ctex 用 `fontset=windows`）。
