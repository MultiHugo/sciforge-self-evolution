# 科研绘图能力的受控自进化：从评测反馈到集中维护

[English](README.md) · 中文

本仓库保存同一科研绘图自进化案例的基础实验，以及由 MultiHugo（张泽宇）整理的反馈服务扩展、技术报告附录和配图。研究从多面板绘图丢失误差棒的问题出发，连接候选修订、独立评测、用户批准与会话内启用，并进一步记录用户上报、服务器保存、管理员处理和客户端回复的流程。

## 报告与配图

- [中文版报告 PDF](appendix/preview.zh.pdf) · [英文版报告 PDF](appendix/preview.en.pdf)
- [中文正文](appendix/case_text.zh.txt) · [英文正文](appendix/case_text.en.txt)
- [中文 LaTeX](appendix/case_appendix.zh.tex) · [英文 LaTeX](appendix/case_appendix.en.tex)
- [完整材料包](appendix/case-materials.zip)
- [论文引用的固定版本](https://github.com/MultiHugo/sciforge-self-evolution/tree/appendix-2026-12-10-v1)

![受控自进化与用户反馈](appendix/figures/figure_1_feedback_and_evolution.svg)

| 配图 | SVG | PDF |
| --- | --- | --- |
| 修订、启用与集中反馈 | [图 1](appendix/figures/figure_1_feedback_and_evolution.svg) | [PDF](appendix/figures/figure_1_feedback_and_evolution.pdf) |
| 配对评测与版本就绪时间 | [图 2](appendix/figures/figure_2_archived_results.svg) | [PDF](appendix/figures/figure_2_archived_results.pdf) |
| 服务器反馈处理流程 | [图 3](appendix/figures/figure_3_server_feedback_sequence.svg) | [PDF](appendix/figures/figure_3_server_feedback_sequence.pdf) |

## 主要记录

基础实验中，五组有反馈试验有三组通过全部八个公开场景，无反馈支路有一组；隐藏评测中有反馈支路三组更高、两组持平，最高为 2/5。十组配对运行中，会话内激活与冷启动的版本就绪时间中位数分别为 0.93 秒和 30.97 秒。五次故障注入均恢复稳定版本。

2026 年 12 月 8 日的反馈服务部署迁入两条已有报告、接收一条新测试报告，并记录两次管理员变更。客户端展示公开回复和关闭状态，服务重启后报告及回复仍可读取。逐项来源见 [source-index.json](appendix/evidence/source-index.json)。

## 文件与复现

`appendix/` 是当前报告材料；`outputs/`、`scripts/`、`provenance/` 保留基础实验的原始记录。新增材料使用随仓库提供的输入，不依赖维护者电脑上的私有工作目录。

在 Windows、Python 3.14、TeX Live/XeLaTeX 及系统 Arial、Times New Roman 和中文字体环境下运行：

```powershell
cd appendix
python -m pip install -r requirements.txt
python -X utf8 build_appendix.py
xelatex -interaction=nonstopmode -halt-on-error preview.en.tex
xelatex -interaction=nonstopmode -halt-on-error preview.en.tex
xelatex -interaction=nonstopmode -halt-on-error preview.zh.tex
xelatex -interaction=nonstopmode -halt-on-error preview.zh.tex
```

正文由 `report_content.py` 维护，图 1 由 `redesign_figure1.py` 在原图上扩展，图 2、3 由 `redesign_figures23.py` 生成。基础实验的复现说明见 [原版 README](README.base.md)。

## 来源与署名

本仓库派生自 [jiweichen28-web/sciforge-self-evolution](https://github.com/jiweichen28-web/sciforge-self-evolution/tree/71f09166e17284c35a1427256ea90976fef25ea5)。原始实验、数据与 H1/H2 图保留其来源和提交历史；反馈服务扩展、双语附录及新增配图由 MultiHugo 整理。图 1 直接扩展原版 H1，图 2 使用基础实验的归档数据，图 3 使用新增部署的公开验收摘要。
