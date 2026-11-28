# Phase 0 feasibility probe

Phase 0 tested whether the released SciForge host could reproduce a real scientific-plotting defect and activate an approved replacement while preserving the working session and artifact bindings. The probe candidate changed the package version only. [Formal T02 repair patch](T02_winning_candidate_source.patch)

| Check | Observed result |
| --- | --- |
| Standalone line | Both uncertainty bars rendered. The checker measured intervals of approximately [−0.8509, −0.4481] and [−0.4013, −0.0976] mV. |
| Same line nested in a multi-panel figure | Both bars were absent. Repeating the request with a fresh operation reproduced a byte-identical PNG. |
| Native calibration workflow | The agent saved code, executed it and published a figure and bias table from 960 simulated observations. |
| Calibration acceptance controls | The original and a valid layout variant passed. The checker detected the altered upper endpoint for I-B in the controlled error figure while its CSV stayed fixed. |
| Version-only activation | The approved signed package advanced the capability generation from 1 to 2 in the same process and Codex session. The old figure and its bindings were readable and the new figure passed the artifact check. |
| Restart persistence | The restarted process loaded the candidate and generated a passing figure. The calibration PNG and bias CSV matched the baseline bytes. |

[Standalone line](../outputs/phase0_native_single.png) · [Nested line](../outputs/phase0_native_panel.png) · [Calibration figure](../outputs/phase0_calibration_baseline.png) · [Bias table](../scripts/fixtures/phase0_bias.csv)

## Runtime and timing

The host was SciForge 0.2.18 on macOS arm64. The formal market IPC activated 0.4.0-mvp.14-phase0 over signed baseline 0.4.0-mvp.13. Time from trigger to registered target readiness was 981.5 ms. In the separate model-driven turn, executePython completed at 30.597 s, publishRun at 35.912 s and the turn at 38.770 s from the trigger. Archived source checks passed 93/93 host development-plugin tests and 119/119 plotting-plugin tests once Matplotlib was configured.

The historical baseline package's exact source commit remains unverified. Phase 0 approval covered only its version probe. [Phase 0 evidence and digest index](phase0_log_index.md) · [Formal timing ledger](../outputs/tables/table_H2_summary.json)
