# Appendix H: Live in-session repair and hot-swap evolution of a scientific plotting plugin

## H.1 Research background and roles

Scientific plotting is a useful setting for studying whether a research system can correct a capability while retaining the context and provenance of an ongoing analysis. A calibration task in SciForge used simulated instrument measurements to generate a figure and a table of bias and uncertainty. The installed plotting plugin rendered uncertainty bars for a standalone line but omitted them when the same series appeared inside a multi-panel figure. This discrepancy motivated a repair of how the plugin handled nested series.

The experiment assigned repair, assessment and deployment to distinct roles. The in-session agent edited and built the plotting plugin in an isolated workspace. An independent evaluator scored candidate behavior against predefined assertions and returned structured counterexamples in the feedback-guided branch. A human authorized the exact signed package for runtime activation.

## H.2 Self-evolution workflow and behavioral contract

The DSH plugin architecture described in Methods lets SciForge replace the plotting capability within an active session (Fig. H1). The agent revises the plugin implementation and builds the candidate locally. Once the candidate passes acceptance and a human approves the signed package, the plugin lifecycle management interface verifies the package and advances the active runtime version. SciForge reruns the research task in the original session and completes the provenance record. If activation fails, the host intercepts the fault and restores the previous stable version before replaying the task.

The behavioral contract preserves the tool interface, workspace permissions and provenance of existing figures while allowing changes to plugin source, validation and templates. Each plotted point must retain its corresponding uncertainty across nested panels and independent series. The plugin must handle symmetric and asymmetric intervals and provide structured diagnostics for malformed inputs. A public scenario passes when all its registered assertions succeed. Lifecycle checks in the isolated acceptance environment use pre-authorized automated approvals. The runtime activation benchmark uses human approval of the signed packages.

![Fig. H1. DSH plugin repair, live activation and automatic rollback in an active SciForge session.](https://raw.githubusercontent.com/jiweichen28-web/sciforge-self-evolution/main/outputs/figures/figure_H1.png)

**Fig. H1 | DSH workflow for in-session repair and activation.** A plotting defect encountered during a research task initiates an agent-led source edit and local build. Independent acceptance checks return counterexamples for another repair iteration. A candidate that passes can proceed to human approval of the signed package. The host verifies the package and activates the new runtime version in the existing session. If activation fails, the host restores the previous stable version. The session reruns the task with the active version and records the provenance of the resulting artifacts. The paired repair trial design is described below.

## H.3 Key results

### Live activation, restart comparison, and fault-tolerant rollback

Live activation shortened version readiness while preserving both the research session and the application process. In ten counterbalanced AB/BA comparisons using the same signed package, the median within-pair difference was −30.032 s (live activation minus cold application restart, Fig. H2c and Table H2). The cold path measured end-to-end latency from installation submission through application shutdown, restart and version readiness. Both paths retained the original research session, which the cold path reopened in a new process. The installed signed baseline and the rebuilt source baseline used for acceptance scoring had distinct package digests.

Controlled activation faults were intercepted and rolled back in all five runs, with the stable version restored and the provenance record completed. The first verified plot followed readiness by approximately 10.0 s across paths. This interval primarily reflects the fixed workload of 10,000 bootstrap resamples and Matplotlib rendering in a separate Python process, along with verification of the result. The workload made zero model calls. For rollback, the reported endpoint includes verification of the restored plot and its provenance.

### Autonomous defect repair across five independent trials

Structured feedback improved public acceptance in two of five paired trials and tied in the other three. Each trial forked the shared first-round source state and equivalent session context into two follow-up branches with equal budgets. Only the feedback-guided branch received the evaluator’s counterexamples. In T02, feedback took public acceptance from three passes to all eight, with the multi-series interval and legend checks passing on the final submission (Fig. H2a,b). All five trials proceeded with no human source edits or debugging prompts.

Feedback increased follow-up compute in four trials. In those trials, it used 2.3–5.3 times as many output tokens and 2.1–3.9 times as much agent time as the no-feedback branch. T03 used fewer tokens and less agent time with feedback, with both endpoints passing all eight public scenarios (Table H1). The T03 first round exceeded the 30,000-output-token cap by 195 tokens (0.65%) and received a protocol score of zero. The paired comparison for T03 therefore uses the two eligible follow-up endpoints.

![Fig. H2. Public scenario acceptance, paired agent cost, and matched activation and rollback timings.](https://raw.githubusercontent.com/jiweichen28-web/sciforge-self-evolution/main/outputs/figures/figure_H2.png)

**Fig. H2 | Public acceptance, repair cost and update latency.** **a**, Scenario outcomes for the rebuilt source baseline and the final feedback-guided endpoint of each trial, with the T02 feedback trajectory below. **b**, Lines connect the shared first-round and two follow-up scores within each trial. T03’s first-round zero denotes the token-cap stop. Bars show branch output tokens, with feedback-to-no-feedback ratios. **c**, Lines join readiness measurements for the same signed package in counterbalanced pairs. Diamonds mark medians. Rollback points show restoration of the stable version. Its verified-plot value includes the full recovery checks.

**Table H1 | Public acceptance, plugin-scoped blind scores and agent cost.**

| Trial | Round 1 (public /8) | No-feedback (public /8) | Feedback-guided (public /8) | Plugin-scoped hidden (WF vs. NF, /5) | Output tokens (NF / WF) | Agent time, min (NF / WF) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 5/8 | — | — | 0/5 | — | — |
| T01 | 7/8 | 7/8 | 7/8 | 2 vs. 1 | 15,494 / 37,013 | 11.7 / 24.6 |
| T02 | 3/8 | 3/8 | 8/8 | 1 vs. 0 | 14,041 / 46,572 | 9.3 / 33.5 |
| T03 | 0/8* | 8/8 | 8/8 | 1 vs. 1 | 12,731 / 3,497 | 7.8 / 3.0 |
| T04 | 7/8 | 7/8 | 8/8 | 2 vs. 1 | 8,051 / 42,746 | 6.2 / 24.4 |
| T05 | 7/8 | 7/8 | 7/8 | 1 vs. 1 | 17,325 / 39,084 | 11.0 / 26.5 |

The rebuilt source baseline precedes agent repair. *T03 Round 1 was scored zero under the token-cap rule. Branch costs cover the follow-up window. NF, no feedback. WF, feedback-guided.

**Table H2 | Same-package activation and recovery from controlled faults.**

| Update path | Verified runs | Version readiness, s (median [range]) | First verified plot, s (median [range]) | Session & process preserved | Provenance complete |
| --- | ---: | ---: | ---: | ---: | ---: |
| In-session hot activation | 10/10 | 0.932 [0.923–0.964] | 10.947 [10.883–11.436] | 10/10 & 10/10 | 10/10 |
| Cold application restart | 10/10 | 30.973 [30.627–31.729] | 40.946 [40.601–41.653] | 10/10 & 0/10 | 10/10 |
| Faulty-package rollback | 5/5 | 1.131 [1.126–1.140] | 11.148 [11.106–11.619]* | 5/5 & 5/5 | 5/5 |

Session continuity refers to the original research thread, and process continuity refers to the original application process. *The rollback value marks completion of full recovery verification, including the first plot.

Blind evaluation on the five scenarios that directly exercised the plotting plugin (H03, H04, H09, H10 and H12) favored feedback in three of five trials, with no declines, a highest endpoint score of 2/5 and a source baseline of 0/5. The other seven scenarios, whose verdicts are also archived in the public repository, tested axis limits and empty-input behavior in a calibration script held fixed across plugin versions and did not distinguish those versions.

## H.4 Case value

Live in-session activation lets researchers correct a plotting capability at the point where the defect affects their work. Through the DSH plugin interface, a signed repair can become available in the original session, where the researcher can rerun the analysis and inspect the updated artifacts alongside earlier results. The provenance record connects each artifact to its inputs, invocation and active plugin version, allowing the two results to be reviewed under their respective execution conditions.

The measurements cover one plotting plugin on one host. The experiment used sandboxed workspaces under a single user account, and its isolation evidence applies to that boundary.

## H.5 Data and code availability

The public repository archives the calibration inputs and reference implementation, acceptance specifications and verdicts, paired timing measurements, provenance summaries and figure source. [SciForge self-evolution repository](https://github.com/jiweichen28-web/sciforge-self-evolution)
