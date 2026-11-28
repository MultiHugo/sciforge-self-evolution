# SciForge In-Situ Runtime Self-Evolution Case Study

Case 8, Appendix H, tests whether SciForge can repair a scientific plotting capability and activate the signed revision in an ongoing research session. The case starts with a native rendering defect. Uncertainty bars appear in a standalone line plot and disappear when the same line is embedded in a multi-panel figure. The agent repairs the plotting plugin, an independent evaluator scores the candidates, and a human approves the exact package used in the runtime benchmark. [Appendix H](outputs/appendix_H_final.en.md) · [Phase 0 evidence](provenance/phase0_probe_report.md)

## Measured results

| Measure | Observed result |
| --- | --- |
| H1 · Public acceptance | 8/8 at 3/5 feedback endpoints and 1/5 no-feedback endpoints. The common control scored 5/8. |
| H1 · Paired blind acceptance | Feedback minus no feedback had a median gain of 1 of 12 scenarios, with 3 improvements, 2 ties and 0 declines. The highest absolute blind score was 2/12. |
| H1 · Human intervention | 0 human source edits and 0 human debugging prompts. The public evaluation ledger recorded 60 approvals. |
| H2 · Same-package readiness | Median 0.932 s in session and 30.973 s after restart across 10 counterbalanced pairs. The median within-pair difference was −30.032 s. |
| H2 · Session and process continuity | In-session activation preserved both the renderer session and main-process PID in 10/10 attempts. Restart preserved both in 0/10 attempts. Both paths recovered the original Codex thread in 10/10 attempts. |
| H2 · Controlled rollback | 5/5 faulty-package activations were intercepted and recovered, with a median recovery time of 11.148 s. |

[Table H1 data](outputs/tables/table_H1_data.json) · [Table H2 data](outputs/tables/table_H2_summary.json) · [Blind verdicts](outputs/tables/blind_eval_summary.json)

![Figure H2 showing public acceptance, paired blind scores, and activation readiness](outputs/figures/figure_H2.png)

[Figure H2 vector](outputs/figures/figure_H2.svg) · [Figure S1 all-trial heatmap](outputs/figures/figure_S1_all_trials_heatmap.png)

## Reproduce the public results

Run from the repository root using Python 3.14. The archived figures were rendered with Matplotlib 3.11.2, NumPy 2.5.5 and Pillow 13.0.0.

~~~bash
shasum -a 256 -c SHA256SUMS.txt
python3 -m venv .venv
. .venv/bin/activate
python -m pip install matplotlib==3.11.2 numpy==2.5.5 pillow==13.0.0
python scripts/verify_suite.py selfcheck
out=$(mktemp -d)
python scripts/reference.py --output-dir "$out"
cmp scripts/calibration.csv "$out/calibration.csv"
SCIENTIFIC_FIGURES_INPUT_DIR="$out" SCIENTIFIC_FIGURES_OUTPUT_DIR="$out" python scripts/calibration_plot.py
python scripts/plot_figure_H2.py --output-dir "$out"
~~~

The verifier checks the archived calibration plot and recorded bias table against the regenerated reference, tests the observed standalone and multi-panel behavior, checks a synthetic geometry control, and recomputes the paired summaries from published records. The plotting script rebuilds Figures H2 and S1. The archived runtime timing and blind scoring can be audited from the public measurements, verdicts and commitments. Replaying them requires the original release environment and evaluator-held materials. [Phase 0 checksums](provenance/SHA256SUMS_phase0.txt) · [Protocol checksums](provenance/SHA256SUMS_protocol.txt)

## Public materials

| Directory | Contents |
| --- | --- |
| [outputs/](outputs/) | Appendix H, manuscript figures, Phase 0 native and calibration figures, and machine-readable results |
| [provenance/](provenance/) | Phase 0 evidence index, frozen protocol, budget amendment, isolation results, blind commitments, tool-call audit, public round ledger, and selected T02 plotting-plugin patch |
| [scripts/](scripts/) | Calibration generator and replay, offline verifier, manuscript figure code, evaluation specifications, prompt templates and public geometry fixtures |

The calibration input is synthetic, with 960 observations across three instruments. The blind release contains verdicts, aggregate scores, scenario specifications and SHA-256 commitments. Hidden inputs and expected outputs remain with the independent evaluator. The T02 patch contains changes to the scientific-plotting plugin. Signed packages, the private host source and raw execution receipts remain in the research archive. The public provenance documents summarize the original logs. The shared calibration replay's fixed axis and diagnostic limitations constrain the absolute blind scores. [Limitations](outputs/appendix_H_final.en.md#h5--limitations) · [Frozen protocol](provenance/frozen_protocol.md)
