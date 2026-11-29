# Appendix H: Runtime self-evolution of SciForge capabilities within active sessions

## Research background and roles

SciForge supports review-gated evolution of runtime capabilities during an active analysis while preserving the research session and its evidence chain. To test this mechanism, we used a scientific plotting plugin tasked with generating a bias-and-uncertainty figure and summary table from simulated calibration data. The installed plugin drew error bars in single-panel plots but omitted them when the same series appeared in a multi-panel figure.

Separating autonomous code revision, automated evaluation, and human approval keeps runtime evolution auditable. The in-session agent edits and builds the plugin in an isolated workspace, an automated test suite evaluates each candidate against fixed checks and reports failing cases, and the researcher approves the signed package before it is loaded into the workspace.

## Self-evolution workflow and capability specification

Built on the DSH plugin architecture, SciForge upgrades runtime capabilities in place and rolls back automatically on activation faults (Fig. H1). After the agent revises and builds a plugin locally, candidates passing automated evaluation are packaged, signed, and submitted for researcher approval. Once approved, the plugin manager verifies and activates the new version in the active session, reruns the analysis, and records updated provenance. If activation fails, the host restores the previous stable version before resuming the task.

The capability specification permits internal code improvements while keeping tool interfaces, workspace permissions, and existing provenance intact. For the calibration task (960 simulated observations across three instruments with 10,000 bootstrap resamples), every data point must retain its symmetric or asymmetric error bars across multi-panel and multi-series layouts, and invalid inputs must return error diagnostics.

We ran five independent evolution trials (T01–T05) in SciForge’s internal Codex sessions (`gpt-6.2-sol`), evaluated against eight public scenarios and five blind hidden scenarios using a source-built baseline with identical plotting behavior. Each trial began with one initial round (up to 25 min and 30,000 output tokens) and then branched from the same code and session state into paired no-feedback and feedback-guided arms (each capped at 35 min, 50,000 output tokens, and three submissions), with only the feedback-guided arm receiving failing-case diagnostics from the test suite.

![Fig. H1. The DSH self-evolution loop in an active SciForge session.](figures/figure_H1.png)

**Fig. H1 | Runtime self-evolution under DSH.** Solid arrows trace the primary loop from the active research session through agent revision, automated evaluation, trusted signing and researcher approval, in-session activation, and a verified rerun that preserves the evidence chain. The upper dashed arrow returns failing-case feedback to the agent for iterative revision. The lower dashed arrow intercepts an activation fault, restores the previous stable version, and rejoins the original session at the rerun.

## Key results

### Autonomous capability evolution across five independent trials

Across all five trials, the agent autonomously generated all source edits without human debugging prompts. Compared with the baseline plugin, which passed five of the eight public scenarios, three feedback-guided candidates and one no-feedback candidate passed all eight (Fig. H2a,b). Feedback improved public acceptance in two trials—raising T02 from three to all eight scenarios—and matched the no-feedback branch in the other three.

All trials operated within fixed resource budgets, with feedback guidance trading additional follow-up compute for stronger acceptance in most runs (Table H1). In four trials, the feedback-guided branch used 2.3–5.3 times as many follow-up output tokens and 2.1–3.9 times as much agent time as the no-feedback branch. T03 was the exception because its initial round reached the output-token limit before submission. Guided by test feedback, the follow-up branch finished and packaged the pending changes quickly, using less than one-third the output tokens and under half the agent time of the no-feedback branch while both passed all eight public scenarios.

Independent blind testing on five hidden scenarios confirmed stronger generalization with feedback. Whereas the baseline passed none, every feedback-guided candidate passed one or two hidden scenarios, outperforming the no-feedback branch in three trials and matching it in two, with T01 and T04 reaching the highest score of two scenarios. The hidden suite covered negative-coordinate asymmetric error bars, shared-axis multi-panel series, mixed zero and nonzero widths, invalid-input handling, and plugin activation and version switching. The three scenarios missed across candidates combined stricter boundary constraints with version-switching checks beyond the scope of public feedback.

![Fig. H2. Public acceptance, paired evolution cost, and activation and rollback timings.](figures/figure_H2.png)

**Fig. H2 | Public acceptance, evolution cost, and update latency.** **a**, Public scenario outcomes for the source baseline and the final feedback-guided candidates (*n* = 5 trials), with the T02 trajectory below. **b**, Lines connect public scenario scores for the shared first round and the two follow-up branches within each trial, where T03’s first-round zero reflects reaching the output-token limit before submission. Bars show follow-up output tokens for each branch, annotated with feedback-to-no-feedback ratios. **c**, Left, version readiness for the same signed package in counterbalanced comparisons (*n* = 10 pairs) and for stable-version recovery (*n* = 5 rollbacks). Lines join paired readiness measurements, and diamonds mark medians. Right, median readiness and verified-plot times for all three paths, where the rollback verified-plot time includes full recovery verification.

**Table H1 | Public acceptance, blind plotting scores, and follow-up token cost.**

| Trial | Round 1 (/8) | Public passed (NF / WF, /8) | Hidden passed (NF / WF, /5) | Output tokens (NF / WF) |
| --- | ---: | ---: | ---: | ---: |
| T01 | 7 | 7 / 7 | 1 / 2 | 15,494 / 37,013 |
| T02 | 3 | 3 / 8 | 0 / 1 | 14,041 / 46,572 |
| T03 | 0* | 8 / 8 | 1 / 1 | 12,731 / 3,497 |
| T04 | 7 | 7 / 8 | 1 / 2 | 8,051 / 42,746 |
| T05 | 7 | 7 / 7 | 1 / 1 | 17,325 / 39,084 |

The baseline plugin passed 5/8 public and 0/5 hidden scenarios. \*T03 Round 1 reached the output-token limit prior to submission. Branch costs cover the follow-up rounds. NF denotes the no-feedback branch, and WF denotes the feedback-guided branch.

### In-session activation, cold restart comparison, and fault-tolerant rollback

In-session activation reduced median version readiness from 31.0 s (cold restart) to 0.9 s while keeping both the research session and application process intact across all ten runs (Fig. H2c and Table H2). Using the first approved candidate passing all public scenarios (T02), we compared in-session activation against cold application restart across ten counterbalanced pairs for the same signed package (median paired difference, −30.0 s, in-session minus cold restart). Both paths preserved the research session and complete provenance, whereas cold restart required reopening the session in a new application process.

Automatic rollback intercepted all five injected activation faults, restoring the stable version in a median of 1.1 s and completing the verified rerun in 11.1 s (Table H2). Across all three paths, generating the first verified plot took roughly 10 s after readiness due to the fixed bootstrap calculation and local Python rendering, with no language-model calls.

**Table H2 | Same-package activation and recovery from injected faults.**

| Update path | Version readiness, s (median [range]) | First verified plot, s (median [range]) | Process preserved |
| --- | ---: | ---: | ---: |
| In-session activation (*n* = 10) | 0.93 [0.92–0.96] | 10.95 [10.88–11.44] | 10/10 |
| Cold application restart (*n* = 10) | 30.97 [30.63–31.73] | 40.95 [40.60–41.65] | 0/10 |
| Faulty-package rollback (*n* = 5) | 1.13 [1.13–1.14] | 11.15 [11.11–11.62]* | 5/5 |

All runs passed independent verification and preserved both the research session and complete provenance. Readiness was measured from activation or installation submission to target-version readiness (or stable-version readiness for rollback). For the two activation paths, plot latency was recorded upon call completion with independent verification of the plot, table, and provenance. \*For rollback, the reported plot time includes full recovery verification.

## Case value

Runtime self-evolution enables a scientific workspace to diagnose capability gaps, iterate on code under automated failure feedback, and deploy authorized updates without leaving an active analysis. In-session activation eliminates application restarts, while automatic rollback safeguards ongoing work against faulty packages. Because every version transition and rerun remains bound to the same research session, researchers can directly compare outputs produced before and after an update along one continuous evidence chain.

## Data and code availability

The calibration inputs and reference implementation, acceptance specifications and verdicts, paired timing measurements, provenance summaries, and figure-generation scripts are archived in the [public repository](https://github.com/jiweichen28-web/sciforge-self-evolution) (see the [commit history](https://github.com/jiweichen28-web/sciforge-self-evolution/commits/main/)).
