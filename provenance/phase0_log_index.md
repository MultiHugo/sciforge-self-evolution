# Phase 0 evidence index

| Archived record group | Public material |
| --- | --- |
| Released client and signed package identities | SHA-256 anchors below and the [frozen protocol](frozen_protocol.md) |
| Calibration publication, numerical reference and acceptance | [Calibration figure](../outputs/phase0_calibration_baseline.png), [recorded bias table](../scripts/fixtures/phase0_bias.csv), [calibration observations](../scripts/calibration.csv), [reference calculation](../scripts/reference.py) and [artifact verifier](../scripts/verify_suite.py) |
| Standalone, nested and repeated native runs | [Standalone PNG](../outputs/phase0_native_single.png), [nested PNG](../outputs/phase0_native_panel.png) and [public artifact manifest](SHA256SUMS_phase0.txt) |
| Activation, readback, restart, timings and test checkpoints | [Phase 0 probe report](phase0_probe_report.md) |

The Phase 0 archive hashes identify the original release and package bytes. The archived repeat PNG matched the published nested PNG, and the archived update and restart outputs matched the baseline calibration PNG and bias table.

| Original artifact | SHA-256 |
| --- | --- |
| SciForge 0.2.18 macOS arm64 release image | 7a076466e2b0d6449753cd58f9da7ebccbc45a0f39c021d76edc661b73e0c7ae |
| Signed baseline package 0.4.0-mvp.13 | 028ac11f516c6f47d921a9915921e688d8219ae3e7aaf0d87db5d9c86c8fdbe6 |
| Approved version-only probe 0.4.0-mvp.14-phase0 | 314b9b7e92c1df10fa264f3bbbcb6063d317343f4ff3f8d93dd3b07f399b547f |
| Independent reference bias table regenerated from the public inputs | 96106eac02a717b64c0af211480444ca8745016e5332dd969bdfbed1a92b624c |

The public record summarizes the logs and preserves the published figure and table bytes. [Phase 0 probe report](phase0_probe_report.md) · [Archive scope](../README.md#public-materials)
