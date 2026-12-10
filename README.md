# Controlled evolution of a scientific plotting capability

English · [中文](README.zh-CN.md)

This repository continues the same SciForge scientific-plotting case from evaluator-guided revision to centralized user feedback. It includes the base experiment and the bilingual technical-report appendix, vector figures and feedback-service acceptance records assembled by **MultiHugo (Zeyu Zhang)**.

## Reports and figures

- [English report PDF](appendix/preview.en.pdf) · [Chinese report PDF](appendix/preview.zh.pdf)
- [English text](appendix/case_text.en.txt) · [Chinese text](appendix/case_text.zh.txt)
- [English LaTeX](appendix/case_appendix.en.tex) · [Chinese LaTeX](appendix/case_appendix.zh.tex)
- [Complete appendix package](appendix/case-materials.zip)
- [Frozen snapshot cited by the report](https://github.com/MultiHugo/sciforge-self-evolution/tree/appendix-2026-12-10-v1)

![Controlled evolution and centralized user feedback](appendix/figures/figure_1_feedback_and_evolution.svg)

| Figure | SVG | PDF |
| --- | --- | --- |
| Candidate revision, activation and user feedback | [Figure 1](appendix/figures/figure_1_feedback_and_evolution.svg) | [PDF](appendix/figures/figure_1_feedback_and_evolution.pdf) |
| Paired evaluation and version readiness | [Figure 2](appendix/figures/figure_2_archived_results.svg) | [PDF](appendix/figures/figure_2_archived_results.pdf) |
| Server feedback processing | [Figure 3](appendix/figures/figure_3_server_feedback_sequence.svg) | [PDF](appendix/figures/figure_3_server_feedback_sequence.pdf) |

## Recorded outcomes

In the base experiment, three of five feedback-guided endpoints passed all eight public scenarios, compared with one endpoint without feedback. Hidden scores were higher with feedback in three pairs and equal in two; the highest was 2/5. Median version readiness was 0.93 s for in-session activation and 30.97 s for cold restart over ten paired runs. All five injected activation faults restored the stable version.

The feedback-service deployment on 8 December 2026 imported two reports, accepted one new desktop test report and recorded two administrator changes. The desktop displayed the public response and closed status, and the report and response persisted across a service restart. See the [claim-to-evidence index](appendix/evidence/source-index.json).

## Repository layout

- `appendix/`: current bilingual report, editable SVGs, vector PDFs, public evidence summaries and generation scripts.
- `outputs/`, `scripts/`, `provenance/`: original base-experiment records and tools.
- [Original README](README.base.md): original study and its reproduction instructions.

## Rebuild the appendix

The documented build uses Windows, Python 3.14, TeX Live/XeLaTeX, Arial, Times New Roman and Windows Chinese fonts. All data inputs are included in the repository.

```powershell
cd appendix
python -m pip install -r requirements.txt
python -X utf8 build_appendix.py
xelatex -interaction=nonstopmode -halt-on-error preview.en.tex
xelatex -interaction=nonstopmode -halt-on-error preview.en.tex
xelatex -interaction=nonstopmode -halt-on-error preview.zh.tex
xelatex -interaction=nonstopmode -halt-on-error preview.zh.tex
```

`report_content.py` contains the bilingual narrative. `redesign_figure1.py` extends the original H1 vector artwork; `redesign_figures23.py` generates Figures 2 and 3. `appendix/SHA256SUMS.json` records hashes of the published appendix inputs and outputs.

## Provenance and attribution

This repository is a continuation of [jiweichen28-web/sciforge-self-evolution at 71f0916](https://github.com/jiweichen28-web/sciforge-self-evolution/tree/71f09166e17284c35a1427256ea90976fef25ea5). Original experiments, data and H1/H2 figures retain their attribution and Git history. MultiHugo assembled the feedback-service extension, bilingual appendix and revised figures. Figure 1 extends H1 directly, Figure 2 uses archived base-case measurements, and Figure 3 uses the new deployment's public acceptance summary.
