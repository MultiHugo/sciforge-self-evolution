# SciForge runtime self-evolution within active sessions

The DSH plugin architecture enables SciForge to improve runtime capabilities in an active research session while preserving its chain of evidence. Appendix H uses a scientific plotting plugin to demonstrate the loop from autonomous repair and independent acceptance to human-authorized in-session activation and automatic rollback. [Appendix H](outputs/appendix_H_final.en.md)

![Fig. H1. DSH runtime self-evolution within an active SciForge session.](outputs/figures/figure_H1.png)

## Results

Three of five feedback-guided endpoints and one of five no-feedback endpoints passed all eight public scenarios, compared with five passes for the rebuilt source baseline. On five hidden plotting scenarios, feedback improved the score in three paired trials and tied in two. The highest endpoint score was 2/5, with a baseline of 0/5. Feedback used 2.3–5.3 times as many follow-up output tokens in four trials. [Public trial data](outputs/tables/table_H1_data.json) · [Per-scenario blind verdicts](outputs/tables/blind_eval_summary.json)

In-session activation reached version readiness in a median of 0.932 s, compared with 30.973 s for installation and cold application restart in ten counterbalanced comparisons of the same signed package. The median paired difference was −30.032 s. Both paths preserved the research session and its provenance in all ten runs. In-session activation also kept the application process and live interface continuous. All five controlled activation faults restored the stable version, with median readiness at 1.131 s and full recovery verification at 11.148 s. [Timing and continuity records](outputs/tables/table_H2_summary.json)

![Fig. H2. Public acceptance, paired repair cost, and activation and rollback timings.](outputs/figures/figure_H2.png)

[Fig. H1 vector](outputs/figures/figure_H1.svg) · [Fig. H2 vector](outputs/figures/figure_H2.svg)

## Reproduce the figures and verify the records

Run the following commands from the repository root with Python 3.14.

```bash
shasum -a 256 -c SHA256SUMS.txt
python3 -m venv .venv
. .venv/bin/activate
python -m pip install matplotlib==3.11.2 numpy==2.5.5 pillow==13.0.0
out=$(mktemp -d)
python scripts/plot_figure_H1.py --output-dir "$out"
python scripts/plot_figure_H2.py --output-dir "$out"
python scripts/verify_suite.py selfcheck
python scripts/reference.py --output-dir "$out"
cmp scripts/calibration.csv "$out/calibration.csv"
SCIENTIFIC_FIGURES_INPUT_DIR="$out" SCIENTIFIC_FIGURES_OUTPUT_DIR="$out" python scripts/calibration_plot.py
```

The offline verifier checks the recorded calibration artifacts and rendering geometry and recomputes paired summaries from the archived measurements and verdicts. Repeating the activation and blind evaluations requires the original release environment and evaluator-held inputs. [Calibration artifact checksums](provenance/SHA256SUMS_phase0.txt) · [Protocol checksums](provenance/SHA256SUMS_protocol.txt)

## Public materials

| Directory | Contents |
| --- | --- |
| [outputs](outputs/) | Appendix H, figures, calibration artifacts, and machine-readable trial results |
| [provenance](provenance/) | Study protocol, source patch, public submission outcomes and cryptographic commitments |
| [scripts](scripts/) | Figure generators, calibration reference, offline verifier and acceptance specifications |

The calibration input is synthetic. The public blind record contains per-scenario verdicts and cryptographic commitments. The evaluator retains the hidden inputs and expected outputs, and the research archive holds the private host source, signed packages and complete execution receipts. [Frozen protocol](provenance/frozen_protocol.md)
