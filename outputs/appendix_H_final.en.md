# Appendix H: Runtime self-evolution of SciForge capabilities within active sessions

## Research background and roles

SciForge supports review-gated evolution of runtime capabilities during an active analysis while preserving the research session and its evidence chain. A scientific plotting plugin provides a concrete instance of this workflow. A calibration task used 960 simulated observations from three instruments and 10,000 bootstrap resamples to produce a figure and a table of bias and uncertainty. The installed plugin rendered uncertainty bars for a standalone line but omitted them when the same series appeared in a multi-panel figure.

Separate roles for autonomous improvement, independent acceptance, and human authorization make runtime self-evolution auditable. The in-session agent edits and builds the capability in an isolated workspace. An independent, deterministic script-based evaluator scores candidates against predefined assertions and returns failure feedback when checks fail. A human authorizes the signed package before runtime activation.

## Self-evolution workflow and capability specification

The DSH plugin architecture enables SciForge to complete the self-evolution loop in place and recover automatically from activation faults (Fig. H1). The agent revises and builds the capability locally. A trusted signing workflow packages candidates that pass independent acceptance and submits the signed packages for human approval. After approval, the plugin manager verifies the signed package and activates the updated version. SciForge reruns the research task in the original session and records the resulting artifacts and their provenance. If activation fails, the host intercepts the fault and rolls back to the previous stable version before resuming execution.

The capability specification allows the agent to improve a capability while preserving tool interfaces, workspace permissions, and existing artifact provenance. For plotting, each point must retain its corresponding uncertainty across panels and independent series. The plugin must render symmetric and asymmetric intervals and return error diagnostics for malformed inputs. A scenario passes when all predefined assertions succeed. While the independent acceptance sandbox automatically permits plugin loading during evaluation, activation in the SciForge runtime requires human approval of the signed package.

Five independent capability-evolution trials (T01–T05) ran in SciForge’s internal Codex sessions using `gpt-6.2-sol`, evaluated against eight public scenarios and five blind-evaluated hidden plotting scenarios. For acceptance scoring, the evaluation sandbox built a source baseline matching the plotting defect and baseline outputs of the installed signed plugin. Round 1 allowed 25 min and 30,000 output tokens for one submission. The paired no-feedback and feedback-guided branches started from the same first-round source state and equivalent session context. Each branch had up to 35 min, 50,000 output tokens, and three additional submissions, with only the feedback-guided branch receiving failure feedback from the evaluator.

![Fig. H1. The DSH self-evolution loop in an active SciForge session.](figures/figure_H1.png)

**Fig. H1 | Runtime self-evolution under DSH.** Solid arrows trace the primary loop from the research task through agent revision, independent acceptance, trusted signing and human approval, in-session activation, and a verified rerun that preserves provenance. The upper dashed arrow returns failure feedback to the agent for iterative revision. The lower dashed arrow intercepts an activation fault, restores the previous stable version, and rejoins the original session at the rerun.

## Key results

### Autonomous capability evolution across five independent trials

Across all five trials, the agent autonomously generated all source edits. The source baseline passed five of eight public scenarios, whereas three feedback-guided final candidates and one no-feedback final candidate passed all eight (Fig. H2a,b). Feedback improved public acceptance in two of five pairs and matched no-feedback performance in the other three, raising T02 from three passes to eight.

All five trials operated under fixed resource budgets, with feedback guidance trading additional follow-up compute for broader public and blind acceptance in most trials. In four trials, the feedback-guided branch used 2.3–5.3 times as many follow-up output tokens and 2.1–3.9 times as much agent time as the no-feedback branch (Table H1). In T03, Round 1 reached the output-token limit prior to submission, and feedback directed the follow-up branch to complete and package the pending changes quickly, using less than one-third the output tokens and under half the agent time of the no-feedback branch while both branches passed all eight public scenarios.

In the independent blind evaluation, all feedback-guided final candidates improved over the source baseline of zero of five, scoring one to two of five and outperforming the no-feedback branch in three of five pairs while matching it in the remaining two. The five hidden scenarios tested negative-coordinate asymmetric intervals, multi-panel shared-axis multi-series rendering, malformed-input handling, and plugin activation and version-switching behavior. The highest blind score was two of five (achieved in T01 and T04); the three remaining scenarios combined stricter multi-factor edge cases with plugin activation and version-switching assertions beyond the scope of public feedback.

![Fig. H2. Public acceptance, paired evolution cost, and activation and rollback timings.](figures/figure_H2.png)

**Fig. H2 | Public acceptance, evolution cost, and update latency.** **a**, Public scenario outcomes for the source baseline and the final feedback-guided candidates (*n* = 5 trials), with the T02 trajectory below. **b**, Lines connect public scenario scores for the shared first round and the two follow-up branches within each trial; T03’s first-round zero reflects reaching the output-token limit prior to submission. Bars show follow-up output tokens for each branch, annotated with feedback-to-no-feedback ratios. **c**, Left, version readiness for the same signed package in counterbalanced comparisons (*n* = 10 pairs) and for stable-version recovery (*n* = 5 rollbacks). Right, median readiness and verified-plot times for all three paths; the rollback verified-plot time includes full recovery verification.

**Table H1 | Public acceptance, blind plotting scores, and agent cost.**

| Trial | Baseline / Round 1 (public) | No-feedback (public) | Feedback-guided (public) | Hidden plotting (NF / WF, /5) | Output tokens (NF / WF) | Agent time, min (NF / WF) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 5/8 | — | — | 0 | — | — |
| T01 | 7/8 | 7/8 | 7/8 | 1 / 2 | 15,494 / 37,013 | 11.7 / 24.6 |
| T02 | 3/8 | 3/8 | 8/8 | 0 / 1 | 14,041 / 46,572 | 9.3 / 33.5 |
| T03 | 0/8* | 8/8 | 8/8 | 1 / 1 | 12,731 / 3,497 | 7.8 / 3.0 |
| T04 | 7/8 | 7/8 | 8/8 | 1 / 2 | 8,051 / 42,746 | 6.2 / 24.4 |
| T05 | 7/8 | 7/8 | 7/8 | 1 / 1 | 17,325 / 39,084 | 11.0 / 26.5 |

The source baseline precedes agent revisions. \*T03 Round 1 reached the output-token limit prior to submission. Branch costs cover the follow-up rounds. NF denotes the no-feedback branch, and WF denotes the feedback-guided branch.

### In-session activation, cold restart comparison, and fault-tolerant rollback

In-session activation brought the updated capability to readiness in a median of 0.932 s while preserving the research session and application process in all ten runs. By the preset selection rule, the first feedback-guided candidate passing all eight public scenarios and receiving human approval—T02’s final feedback-guided candidate—was evaluated across ten counterbalanced AB/BA pairs comparing in-session activation (A) with cold application restart (B) for the same signed package (Fig. H2c and Table H2). In-session readiness was measured from activation submission to version readiness, whereas the cold path measured latency from installation submission through application shutdown, restart, and version readiness, with a median of 30.973 s (median within-pair difference, −30.032 s, in-session minus cold restart). Both paths retained the original research session and complete provenance in all ten runs, with the cold path reopening the session in a new application process.

Automatic rollback recovered from all five injected activation faults, restoring stable-version readiness in a median of 1.131 s and completing the verified rerun in 11.148 s. Across all three paths, the median first verified-plot time was about 10.0 s later than median readiness. Generating the first verified plot included fixed statistical computation, isolated Python rendering, and artifact verification without language-model calls. For the two activation paths, plot latency was recorded upon call completion, and each run underwent independent verification of the plot, table, and provenance. The rollback recovery measurement additionally verified restoration of the stable version and session continuity.

**Table H2 | Same-package activation and recovery from injected faults.**

| Update path | *n* | Version readiness, s (median [range]) | First verified plot, s (median [range]) | Session preserved | Process preserved | Provenance complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| In-session activation | 10 | 0.932 [0.923–0.964] | 10.947 [10.883–11.436] | 10/10 | 10/10 | 10/10 |
| Cold application restart | 10 | 30.973 [30.627–31.729] | 40.946 [40.601–41.653] | 10/10 | 0/10 | 10/10 |
| Faulty-package rollback | 5 | 1.131 [1.126–1.140] | 11.148 [11.106–11.619]* | 5/5 | 5/5 | 5/5 |

Each run passed independent verification for its respective path. Session and process preservation refer to the original research session and application process, respectively. Rollback readiness measures the time until the previous stable version becomes ready. For in-session activation and cold application restart, plot latency was recorded upon call completion with independent verification of the plot, table, and provenance. \*For rollback, the reported plot time includes full recovery verification.

## Case value

Runtime self-evolution equips a scientific workspace to diagnose capability gaps, iterate on code under independent failure feedback, and deploy authorized updates without leaving an active analysis. In-session activation eliminates application restarts while automatic rollback safeguards ongoing work if a candidate package fails to load. Because every version transition and rerun remains bound to the same research session, researchers can directly compare outputs produced before and after an update along one continuous evidence chain.

## Data and code availability

The calibration inputs and reference implementation, acceptance specifications and verdicts, paired timing measurements, provenance summaries, and figure-generation scripts are archived in the [public repository](https://github.com/jiweichen28-web/sciforge-self-evolution) (see the [commit history](https://github.com/jiweichen28-web/sciforge-self-evolution/commits/main/)).
