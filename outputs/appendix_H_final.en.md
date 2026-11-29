# Appendix H: Runtime self-evolution of SciForge capabilities within active sessions

## Research background and roles

SciForge supports governed evolution of runtime capabilities during an active analysis while preserving the research session and its chain of evidence. A scientific plotting plugin illustrates the self-evolution workflow. A calibration task used 960 simulated observations from three instruments and 10,000 bootstrap resamples to produce a figure and a table of bias and uncertainty. The installed plugin rendered uncertainty bars for a standalone line but omitted them when the same series appeared in a multi-panel figure.

Separate roles for autonomous improvement, independent acceptance, and human authorization make runtime self-evolution auditable. The in-session agent edits and builds the capability in an isolated workspace. An independent, deterministic script-based evaluator scores candidates using only predefined assertions and returns structured counterexamples in the feedback-guided branch. A human authorizes the exact signed package for activation.

## Self-evolution workflow and behavioral contract

The DSH plugin architecture lets SciForge complete the self-evolution loop in place and recover automatically from activation faults (Fig. H1). The agent revises and builds the capability locally. A trusted signing workflow packages candidates that pass independent acceptance and submits the signed packages for human approval. After approval, the plugin lifecycle management interface verifies the signed package and activates the updated version. SciForge reruns the research task in the original session and records the resulting artifacts and their provenance. If activation fails, the host intercepts the fault and rolls back to the previous stable version before resuming execution.

The behavioral contract allows the agent to improve a capability while preserving tool interfaces, workspace permissions, and existing artifact provenance. For plotting, each point must retain its corresponding uncertainty across panels and independent series. The plugin must render symmetric and asymmetric intervals and return structured diagnostics for malformed inputs. A public scenario passes when all its registered assertions succeed. The independent acceptance sandbox automatically permits plugin loading for tests, whereas activation in the SciForge runtime requires human approval of the signed package.

Five independent capability-evolution trials (T01–T05) ran in SciForge’s internal Codex sessions using `gpt-6.2-sol`. The installed signed baseline and the rebuilt source baseline used for acceptance scoring had distinct package digests and reproduced the same plotting defect and baseline outputs. Round 1 allowed 25 minutes and 30,000 output tokens for one submission. The paired no-feedback and feedback-guided branches started from the same first-round source state and equivalent session context. Each branch had up to 35 minutes, 50,000 output tokens, and three additional submissions. Only the feedback-guided branch received structured counterexamples from the evaluator.

![Fig. H1. The DSH self-evolution loop in an active SciForge session.](figures/figure_H1.png)

**Fig. H1 | Runtime self-evolution under DSH.** Solid arrows trace the research task through agent revision, independent acceptance, approval of the signed package, in-session activation, and a rerun that records artifact provenance. The upper dashed path returns counterexamples from failed checks to the agent. The lower dashed path restores the stable version after an activation failure and rejoins the original session at the rerun.

## Key results

### Autonomous capability evolution across five independent trials

Across all five trials, the agent made all source edits without human debugging prompts. The source baseline passed five of eight public scenarios, while three feedback-guided endpoints and one no-feedback endpoint passed all eight (Fig. H2a,b). Feedback improved public acceptance in two of five pairs, with ties in the other three. In T02, the feedback-guided score rose from three passes to eight, with the multi-series interval and legend checks passing on the final submission.

All five trials concluded under fixed resource budgets, and in most trials feedback guidance improved blind acceptance at greater computational cost. In four trials, the feedback-guided branch used 2.3–5.3 times as many follow-up output tokens and 2.1–3.9 times as much agent time as the no-feedback branch (Table H1). In T03, both branches passed all eight public scenarios, while the feedback-guided branch used 3,497 output tokens and 3.0 minutes of agent time, compared with 12,731 tokens and 7.8 minutes without feedback. The implementation was nearly complete when Round 1 exceeded the output-token cap by 195 tokens (0.65%) and received a protocol score of zero. The evaluator’s feedback explicitly flagged that Round 1 had ended without an on-time submission after the token cap was exceeded, allowing the feedback-guided branch to finish the implementation and submit it quickly.

In the independent blind evaluation, feedback improved the score in three of five pairs, with two ties and no declines. The source baseline scored zero of five. The three scenarios that no final candidate passed involved stricter assertions on combinations of edge cases and on lifecycle behavior. Among the final candidates, the highest blind score was two of five (achieved in T01 and T04), even when a candidate passed all eight public scenarios.

![Fig. H2. Public acceptance, paired evolution cost, and activation and rollback timings.](figures/figure_H2.png)

**Fig. H2 | Public acceptance, evolution cost, and update latency.** **a**, Public scenario outcomes for the source baseline and the final feedback-guided endpoints (*n* = 5 trials), with the T02 trajectory below. **b**, Lines connect public scenario scores for the shared first round and the two follow-up branches within each trial. T03’s first-round zero denotes the token-cap stop. Bars show branch output tokens and the feedback-to-no-feedback ratios. **c**, Left, version readiness for the same signed package in counterbalanced comparisons (n = 10 pairs) and for stable-version recovery (n = 5 rollbacks). Right, median readiness and verified-plot times for all three paths. Lines join paired readiness measurements, and diamonds mark medians. The rollback verified-plot time includes full recovery verification.

**Table H1 | Public acceptance, blind plotting scores, and agent cost.**

| Trial | Baseline / Round 1 (public /8) | No-feedback (public /8) | Feedback-guided (public /8) | Hidden plotting (NF / WF, /5) | Output tokens (NF / WF) | Agent time, min (NF / WF) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 5/8 | — | — | 0 | — | — |
| T01 | 7/8 | 7/8 | 7/8 | 1 / 2 | 15,494 / 37,013 | 11.7 / 24.6 |
| T02 | 3/8 | 3/8 | 8/8 | 0 / 1 | 14,041 / 46,572 | 9.3 / 33.5 |
| T03 | 0/8* | 8/8 | 8/8 | 1 / 1 | 12,731 / 3,497 | 7.8 / 3.0 |
| T04 | 7/8 | 7/8 | 8/8 | 1 / 2 | 8,051 / 42,746 | 6.2 / 24.4 |
| T05 | 7/8 | 7/8 | 7/8 | 1 / 1 | 17,325 / 39,084 | 11.0 / 26.5 |

The source baseline precedes agent revisions. \*T03 Round 1 was scored zero under the token-cap rule. Branch costs cover the follow-up window. NF denotes the no-feedback branch, and WF denotes the feedback-guided branch.

### In-session activation, cold restart comparison, and fault-tolerant rollback

In-session activation brought the updated capability to readiness in a median of 0.932 s while preserving the research session and application process in all ten runs. The preregistered rule selected the lowest-numbered trial whose feedback-guided endpoint passed all eight public scenarios and whose signed package received human approval. This was T02’s third feedback-guided submission. Ten counterbalanced AB/BA pairs compared the same signed package using in-session activation and cold application restart (Fig. H2c and Table H2). The cold path measured latency from installation submission through application shutdown, restart, and version readiness, with a median of 30.973 s. The median within-pair difference was −30.032 s. Both paths retained the original research session and complete provenance in all ten runs, with the cold path reopening the session in a new application process.

Automatic rollback recovered from all five injected activation faults, restoring stable-version readiness in a median of 1.131 s and completing recovery verification in 11.148 s. The median first verified-plot time was about 10.0 s later than median readiness for each path. The replay included plugin inter-process communication (IPC), separate Python subprocess startup, environment setup, 10,000 bootstrap resamples, and Matplotlib rendering, with no language-model calls. For the two activation paths, plot latency was recorded upon call completion, and the run counted only after independent verification of the plot, table, and provenance. The rollback endpoint additionally required verification of the restored version and session continuity.

**Table H2 | Same-package activation and recovery from injected faults.**

| Update path | n | Version readiness, s (median [range]) | First verified plot, s (median [range]) | Session preserved | Process preserved | Provenance complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| In-session activation | 10 | 0.932 [0.923–0.964] | 10.947 [10.883–11.436] | 10/10 | 10/10 | 10/10 |
| Cold application restart | 10 | 30.973 [30.627–31.729] | 40.946 [40.601–41.653] | 10/10 | 0/10 | 10/10 |
| Faulty-package rollback | 5 | 1.131 [1.126–1.140] | 11.148 [11.106–11.619]* | 5/5 | 5/5 | 5/5 |

All runs passed verification for their respective paths. Session and process preservation refer to the original research session and application process, respectively. Rollback readiness measures the time until the previous stable version becomes ready. For in-session activation and cold application restart, plot latency was recorded upon call completion, and runs were accepted after independent verification of the plot, table, and provenance. \*For rollback, the reported plot time includes full recovery verification.

## Case value

Runtime self-evolution turns tool repairs that would otherwise require maintenance downtime, interrupted analyses, and manual reruns into governed, reversible updates within an active research session. Researchers can directly compare the artifacts produced before and after an update along the same chain of evidence.

## Data and code availability

The calibration inputs and reference implementation, acceptance specifications and verdicts, paired timing measurements, provenance summaries, and figure-generation scripts are archived in the [public repository](https://github.com/jiweichen28-web/sciforge-self-evolution) (see the [commit history](https://github.com/jiweichen28-web/sciforge-self-evolution/commits/main/)).
