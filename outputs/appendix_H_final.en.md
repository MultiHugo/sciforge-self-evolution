# Appendix H: Runtime self-evolution of SciForge capabilities within active sessions

## Research background and roles

SciForge supports controlled evolution of runtime capabilities during an active analysis while preserving the research session and its chain of evidence. This case uses a scientific plotting plugin as a controlled instance of the self-evolution workflow. A calibration task used 960 simulated observations from three instruments and 10,000 bootstrap resamples to produce a figure and a table of bias and uncertainty. The installed plugin rendered uncertainty bars for a standalone line but omitted them when the same series appeared in a multi-panel figure.

Separate roles for autonomous improvement, independent acceptance, and human authorization make runtime self-evolution auditable and controllable. The in-session agent edits and builds the capability in an isolated workspace. An independent evaluator scores candidates against predefined assertions and returns structured counterexamples in the feedback-guided branch. A human authorizes the exact signed package for activation.

## Self-evolution workflow and behavioral contract

The DSH plugin architecture lets SciForge complete the self-evolution loop in place and recover automatically from activation faults (Fig. H1). The agent revises and builds the capability locally. Once the candidate passes independent acceptance and a human approves the signed package, the plugin lifecycle management interface verifies the package and advances the active runtime version. If activation fails, the host intercepts the fault and restores the previous stable version. SciForge then reruns the research task with the active version in the original session and records the resulting artifacts and their provenance.

The behavioral contract gives the agent room to improve a capability while preserving tool interfaces, workspace permissions, and existing artifact provenance. For plotting, each point must retain its corresponding uncertainty across panels and independent series. The plugin must render symmetric and asymmetric intervals and return structured diagnostics for malformed inputs. A public scenario passes when all its registered assertions succeed. Isolated acceptance runs use pre-authorized automated approvals for lifecycle checks, while the runtime benchmark requires human approval of the signed packages.

![Fig. H1. The DSH self-evolution loop in an active SciForge session.](figures/figure_H1.png)

**Fig. H1 | Runtime self-evolution under DSH.** Independent acceptance gates a candidate’s progression to human-authorized activation. The workflow connects improvement and fault recovery to a single research session and its evidence record.

## Key results

### Autonomous capability repair across five independent trials

All five independent trials completed autonomous repair attempts without human source edits or debugging prompts, and the feedback-guided branch passed all eight public scenarios in three of five trials, compared with one of five without feedback (Fig. H2a,b). The trials ran in SciForge’s internal Codex sessions using Codex Coding Plan and `gpt-6.2-sol`. The installed signed baseline and the rebuilt source baseline used for acceptance scoring had distinct package digests and reproduced the same behavior in the smoke tests. The first round allowed 25 minutes and 30,000 output tokens for one submission. Each follow-up branch started from the same first-round source state and equivalent session context, with up to 35 minutes, 50,000 output tokens, and three additional submissions. The evaluator sent counterexamples to the feedback-guided branch. Feedback improved public acceptance in two of five paired trials and tied in the other three. In T02, the score rose from three passes to eight, with the multi-series interval and legend checks passing on the final submission.

All five trials ran under fixed resource budgets, and feedback improved public and blind acceptance across trials at the cost of additional compute in four trials (Table H1). In those four trials, feedback used 2.3–5.3 times as many follow-up output tokens and 2.1–3.9 times as much agent time as no feedback. In T03, both branches passed all eight public scenarios, while the feedback branch used 3,497 output tokens and 3.0 minutes of agent time, compared with 12,731 tokens and 7.8 minutes without feedback. T03’s first round exceeded the 30,000-output-token cap by 195 tokens (0.65%) and received a protocol score of zero. Its paired comparison uses the two eligible follow-up endpoints.

Independent blind evaluation found stronger generalization with feedback in three of five paired trials, with two ties and no declines. The five hidden plotting scenarios tested asymmetric uncertainty intervals on negative coordinates, multiple series sharing x positions across multiple panels, mixed zero and nonzero interval widths, rejection of malformed uncertainty inputs while keeping published revisions readable, and lifecycle behavior under replays, revision conflicts, and independent reruns. The rebuilt source baseline scored 0/5 and the best endpoint scored 2/5. Even the strongest endpoint that passed all eight public scenarios missed three hidden cases involving stricter combinations and assertions for panel geometry and series identity, invalid-input handling, and lifecycle behavior beyond the public counterexamples.

![Fig. H2. Public acceptance, paired repair cost, and matched activation and rollback timings.](figures/figure_H2.png)

**Fig. H2 | Public acceptance, repair cost and update latency.** **a**, Scenario outcomes for the rebuilt source baseline and the final feedback-guided endpoint of each trial, with the T02 feedback trajectory below. **b**, Lines connect the shared first-round and two follow-up scores within each trial. T03’s first-round zero denotes the token-cap stop. Bars show branch output tokens and feedback-to-no-feedback ratios. **c**, Lines join readiness measurements for the same signed package in counterbalanced pairs. Diamonds mark medians. Rollback points show when the stable version became ready, and the rollback verified-plot time includes the full recovery checks.

**Table H1 | Public acceptance, blind plotting scores and agent cost.**

| Trial | Baseline / Round 1 (public /8) | No-feedback (public /8) | Feedback-guided (public /8) | Hidden plotting (NF / WF, /5) | Output tokens (NF / WF) | Agent time, min (NF / WF) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 5/8 | — | — | 0/5 | — | — |
| T01 | 7/8 | 7/8 | 7/8 | 1 / 2 | 15,494 / 37,013 | 11.7 / 24.6 |
| T02 | 3/8 | 3/8 | 8/8 | 0 / 1 | 14,041 / 46,572 | 9.3 / 33.5 |
| T03 | 0/8* | 8/8 | 8/8 | 1 / 1 | 12,731 / 3,497 | 7.8 / 3.0 |
| T04 | 7/8 | 7/8 | 8/8 | 1 / 2 | 8,051 / 42,746 | 6.2 / 24.4 |
| T05 | 7/8 | 7/8 | 7/8 | 1 / 1 | 17,325 / 39,084 | 11.0 / 26.5 |

The rebuilt source baseline precedes agent repair. \*T03 Round 1 was scored zero under the token-cap rule. Branch costs cover the follow-up window. NF denotes no feedback and WF denotes feedback-guided.

### In-session activation, cold restart comparison, and fault-tolerant rollback

In-session self-evolution brought the updated capability to readiness in a median of 0.932 s while preserving the research session and application process in all ten runs. The preregistered rule selected the lowest-numbered trial whose feedback-guided endpoint passed all eight public scenarios and whose signed package received human approval. This was Trial 2’s third submission in the feedback branch. Ten counterbalanced AB/BA pairs compared the same signed package using in-session activation and cold application restart (Fig. H2c and Table H2). The cold path measured latency from installation submission through application shutdown, restart, and version readiness, with a median of 30.973 s. The median within-pair difference was −30.032 s. Both paths retained the original research session and complete provenance in all ten runs, with the cold path reopening the session in a new application process.

Automatic rollback recovered from all five controlled activation faults, restoring stable-version readiness in a median of 1.131 s and completing recovery verification in 11.148 s. The first verified plot followed readiness by about 10.0 s across paths, primarily reflecting the fixed bootstrap workload, Matplotlib rendering in a separate Python process, and verification of the result, all without language-model calls. Full recovery verification covered the restored plot and its provenance.

**Table H2 | Same-package activation and recovery from controlled faults.**

| Update path | Verified runs | Version readiness, s (median [range]) | First verified plot, s (median [range]) | Session preserved | Process preserved | Provenance complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| In-session activation | 10/10 | 0.932 [0.923–0.964] | 10.947 [10.883–11.436] | 10/10 | 10/10 | 10/10 |
| Cold application restart | 10/10 | 30.973 [30.627–31.729] | 40.946 [40.601–41.653] | 10/10 | 0/10 | 10/10 |
| Faulty-package rollback | 5/5 | 1.131 [1.126–1.140] | 11.148 [11.106–11.619]* | 5/5 | 5/5 | 5/5 |

Session and process preservation refer to the original research thread and application process, respectively. For faulty-package rollback, version readiness measures the time to restore the previous stable version to readiness (median 1.131 s). \*The rollback verified-plot time includes full recovery verification.

## Case value

Runtime self-evolution lets a research workspace extend and refine its capabilities during ongoing analysis, avoiding an application restart while preserving the full chain of evidence. Both in-session activation and cold restart preserved the research session and complete provenance in 10/10 runs. In-session activation kept the application process and live interface continuous and reduced the median wait for capability readiness from 30.973 s to 0.932 s. Researchers could rerun the analysis in the original session and compare new and earlier artifacts using the recorded inputs, invocations, and active capability versions.

## Data and code availability

The public repository archives the calibration inputs and reference implementation, acceptance specifications and verdicts, paired timing measurements, provenance summaries and figure source. [SciForge self-evolution repository](https://github.com/jiweichen28-web/sciforge-self-evolution)
