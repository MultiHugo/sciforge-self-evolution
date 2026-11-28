# Appendix H · In-situ self-evolution of SciForge’s runtime capabilities

## Main-text Results

SciForge evolved a runtime capability in place in 10/10 in-session activations while retaining the active session and main-process PID. In 10 counterbalanced comparisons of the same signed package, median target-version readiness was 0.932 s with in-session activation and 30.973 s with restart and load (median paired difference, −30.032 s). SciForge intercepted and rolled back a signed, deliberately faulty package in 5/5 attempts (median recovery, 11.148 s). Across five paired repair trials on the `scientific-plotting` capability, the agent made all candidate code changes with zero human source edits. Three of five feedback endpoints passed all eight public scenarios. In independent blind evaluation, feedback improved the hidden pass count over no feedback in three trials, tied in two and declined in none (median paired gain, +1 of 12). [Paired update attempts](./tables/table_H2_summary.json) · [Repair and intervention records](./tables/table_H1_data.json) · [Blind scores](./tables/blind_eval_summary.json)

## H.1 · Runtime mechanism and experimental roles

A researcher asks SciForge to turn simulated instrument calibration records into a publication figure and a reviewable table of bias and uncertainty, with the input and version attached to the artifacts. We use the `scientific-plotting` plugin as a controlled modular slice of SciForge’s runtime. SciForge’s internal Codex agent revises the plugin in an isolated checkout. A trusted signer packages the revision and a human approves the exact package for the specified purpose and profile. The released SciForge host checks signatures and permissions and activates the capability through its market IPC. For the in-session path, the contribution generation advances from 1 to 2 without restarting the process. The session can retrieve the prior figure with its original bindings and run the new generation. A verified invocation links the source revision and package digest to approval, loaded version and generation, input digest, run, published revision and artifact digests. On an intercepted activation fault, SciForge restores the prior capability and its bindings. [Frozen protocol](../provenance/frozen_protocol.md) · [Candidate approval](./tables/table_H2_summary.json)

The independent **Evaluation Harness** handles trial setup, endpoint freezing, acceptance scoring, feedback delivery and blinded replay. It replaces manual rounds of pointing out errors with scripted delivery of the registered assertion, expectation and observation in the feedback branch, removing discretionary human prompting from that comparison. The other branch receives fixed prompts. Human package approval remains a runtime governance step. Stage C uses deterministic renderer capability IPC replay for timing and independent artifact verification. [Feedback template](../scripts/prompts/feedback.md) · [Stage C measures and receipt digests](./tables/table_H2_summary.json)

**Fig. H1. SciForge’s runtime self-evolution loop and the independent evaluation workflow.** The harness freezes a shared first round, evaluates both branches and blind-scores the frozen endpoints. SciForge provides the agent, package activation, authorization, invocation, artifact binding and recovery paths. The rollback fixture follows its own approval. [Frozen protocol](../provenance/frozen_protocol.md) · [Formal candidate selection](./tables/table_H2_summary.json)

```mermaid
flowchart TB
    subgraph native["SciForge runtime and approved package lifecycle"]
        task["Research task in an active SciForge session"]
        repair["SciForge agent diagnoses and revises the plugin"]
        sign["Trusted signer packages the candidate revision"]
        approve["Human approves the exact package and profile"]
        market["Release market IPC verifies signature and permissions"]
        activate["In-session activation advances generation 1 to 2"]
        evidence["New invocation and old artifact bindings verified in the original session"]
        fault["Separately signed and approved controlled fault"]
        restore["Intercept failed activation and restore prior capability"]
        recovered["Verify restored call, original bindings, session and PID"]
        task --> repair --> sign
        approve --> market --> activate --> evidence
        fault --> market
        market -->|Controlled activation fails| restore --> recovered
    end
    subgraph harness["Independent Evaluation Harness"]
        first["Score and freeze Round 1, then fork equivalent source and context"]
        wf["With feedback: revise and submit using scripted acceptance counterexamples"]
        nf["No feedback: revise and submit using fixed prompts and equal budget"]
        score["Freeze public endpoints and blind-score H01–H12"]
        select["Select the first eligible 8/8 feedback endpoint"]
        first --> wf --> score
        first --> nf --> score
        score --> select
    end
    sign --> first
    select --> approve
```

The frozen contract preserves the release host, market IPC, tool ID `scientific-figures.operation`, permission scope, workspace boundary, session context and old artifact bindings. It allows revisions to plugin implementation, templates, validation, tests and package version. The target behavior associates each plotted point with its own uncertainty, including negative centers and independent series. The contract supports finite, nonnegative symmetric half-widths or paired lower and upper half-widths and requires structured rejection of malformed uncertainty inputs. Bias is measurement minus reference in mV. The reference weights independent calibration-run means equally within each instrument and uses a seeded 10,000-resample percentile bootstrap for the 95% interval. A scenario earns one pass when all registered assertions succeed. [Frozen contract](../provenance/frozen_protocol.md) · [Calibration reference](../scripts/reference.py) · [Public scenario definitions](../scripts/scenarios_public.json)

## H.2 · Phase 0 feasibility

The installed signed baseline drew both uncertainty bars for a standalone line but omitted both when the same series was nested in a multi-panel request. A fresh call reproduced the omission with a byte-identical PNG. Phase 0 also verified that the native agent could create and publish the calibration figure and table. The archived checker accepted the original and a valid layout variant and detected a controlled upper-endpoint error in the rendered figure with the table held fixed. [Standalone figure](./phase0_native_single.png) · [Nested figure](./phase0_native_panel.png) · [Phase 0 probe report](../provenance/phase0_probe_report.md)

Through the release market IPC, a separately approved version-only package changed `0.4.0-mvp.13` to `0.4.0-mvp.14-phase0` and advanced generation 1 → 2 in the same process and Codex session. The agent retrieved the old run and bindings and produced a checked new artifact. The installed candidate also passed the artifact check after a restart. The probe took 981.5 ms from activation trigger to readiness. In the model-driven turn, the new version’s `executePython` and `publishRun` completed at 30.597 s and 35.912 s from the activation trigger, respectively.

Archived source checks passed 93/93 host development-plugin tests and 119/119 plotting-plugin tests after Matplotlib configuration.

## H.3 · Paired acceptance trials

Each trial started with a clean profile and the common signed baseline, fixed model settings and tool permissions. Round 1 had one submission within the amended cap of 25 minutes and 30,000 output tokens. Both follow-up branches inherited the first-round source state and equivalent conversation context and each had a cap of 35 minutes and 50,000 output tokens, with up to three further submissions. The evaluator scored eight public acceptance scenarios at each runnable submission. After all repair agents stopped, the independent evaluator blind-scored the frozen-source control and 15 trial endpoints on H01–H12 under randomized labels. The batch replayed 14 blinded aliases directly, comprising the baseline and 13 trial endpoints. It reused one score for an identical commitment and assigned the T03 first round a protocol zero when it exceeded its token cap. The historical signed package used for Phase 0 and Stage C and the rebuilt frozen-source control used for Stage B scoring have separate package digests. The source control reproduced the two frozen smoke cases. [Frozen protocol](../provenance/frozen_protocol.md) · [Budget amendment](../provenance/budget_amendment.md) · [Blind endpoint records](./tables/blind_eval_summary.json)

The primary comparison was the within-trial difference in hidden scenario passes between feedback and no feedback (WF−NF). The secondary comparison used the shared first-round endpoint as the reference (WF−R1). Both medians were +1 of 12, with a 0 to +1 range. The primary comparison had three improvements and two ties. The secondary comparison had four improvements and one tie. Both had zero declines. Three WF endpoints and one NF endpoint reached 8/8 public passes. In T02, feedback recovered P02 and P06–P08 at the first follow-up and P03 at the third, while preserving P01, P04 and P05 throughout. The best observed hidden endpoint score was 2/12. [T02 round scores](../provenance/public_rounds_T01_T05.json) · [Blind scores](./tables/blind_eval_summary.json) · [Repair results and costs](./tables/table_H1_data.json)

![Figure H2. Public acceptance, hidden paired acceptance and same-package activation latency.](figures/figure_H2.png)

**Fig. H2. In-situ evolution of a SciForge runtime capability.** **a**, T02 public scenario passes by round and branch, alongside endpoint pass fractions for all five trials. NF and WF label the no-feedback and feedback submissions after the shared first round. Plus and minus signs indicate pass and fail. The asterisk marks the protocol zero for T03’s budget-truncated first round. Fig. S1 shows each submitted round, including the common baseline and flagged attempt. The Phase 0 native figure shows the original omission. The separate T02 final P03 verdict records acceptance of the repaired multi-series rendering. **b**, Hidden scenario counts for the common baseline and three endpoint families. Each colored line joins one trial and is offset horizontally to expose ties. Open diamonds mark endpoint medians and the common baseline. The vertical axis focuses on the observed scores from 0 to 2 of 12. **c**, Each line links the two readiness measurements for one of 10 counterbalanced same-package pairs. Small horizontal offsets distinguish pairs at each path. Blue lines denote AB order and gray lines denote BA. Open diamonds mark median readiness. The annotated paired median uses the ten within-pair A−B differences. The first-correct-figure times come from renderer IPC replay. Continuity refers jointly to the original renderer session and main-process PID. Rollback results summarize a separate batch of five controlled activation faults. [H2 vector](figures/figure_H2.svg) · [S1 vector](figures/figure_S1_all_trials_heatmap.svg) · [S1 raster](figures/figure_S1_all_trials_heatmap.png) · [Phase 0 native figure](./phase0_native_panel.png) · [Public round ledger](../provenance/public_rounds_T01_T05.json) · [Blind scores](./tables/blind_eval_summary.json) · [Latency and continuity data](./tables/table_H2_summary.json)

### Table H1 · Repair effectiveness, cost and intervention audit

Scores are passes over registered scenarios. Costs and counts in the branch rows cover that branch’s follow-up window. They exclude the shared first round. The paired rows are signed differences between the listed windows. “Submitted / timely” includes an attempted but ineligible submission. The failure column lists build failures, noncompliant rounds, public execution failures, hidden scenario execution failures and hidden endpoint execution failures in that order. The “over cap” column reports output tokens and agent seconds beyond the corresponding limits. Public approvals cover candidate evaluation and lifecycle checks in the authorized evaluation profiles. The baseline cost cells are inapplicable. [Baseline public results](../provenance/public_rounds_T01_T05.json) · [H1 endpoints, costs and failure stages](./tables/table_H1_data.json) · [Blind verdicts](./tables/blind_eval_summary.json)

<!-- BEGIN H1 -->
| Trial | Endpoint | Public | Hidden | Submitted / timely | Feedback returns | Agent s | Evaluator s | Output tokens | Over cap (tokens / s) | Failures (5 counts) | Audit (approvals / prompts / edits) | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Common | Baseline | 5/8 | 0/12 | — | — | — | — | — | — | — | — | [Public control](../provenance/public_rounds_T01_T05.json) |
| T01 | R1 | 7/8 | 1/12 | 1 / 1 | 0 | 760.9 | 121.6 | 21,878 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 2 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T01 | NF | 7/8 | 1/12 | 3 / 3 | 0 | 699.8 | 371.8 | 15,494 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T01 | WF | 7/8 | 2/12 | 3 / 3 | 3 | 1477.6 | 357.0 | 37,013 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T01 | WF−NF | +0/8 | +1/12 | +0 / +0 | +3 | +777.8 | -14.8 | +21,519 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +0 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T01 | WF−R1 | +0/8 | +1/12 | +2 / +2 | +3 | +716.7 | +235.5 | +15,135 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +4 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T02 | R1 | 3/8 | 0/12 | 1 / 1 | 0 | 795.1 | 75.5 | 22,680 | 0 / 0.0 | 0 / 0 / 3 / 5 / 0 | 0 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T02 | NF | 3/8 | 0/12 | 3 / 3 | 0 | 555.5 | 216.5 | 14,041 | 0 / 0.0 | 0 / 0 / 9 / 5 / 0 | 0 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T02 | WF | 8/8 | 1/12 | 3 / 3 | 3 | 2011.1 | 358.9 | 46,572 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T02 | WF−NF | +5/8 | +1/12 | +0 / +0 | +3 | +1455.7 | +142.4 | +32,531 | +0 / +0.0 | +0 / +0 / -9 / -5 / +0 | +6 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T02 | WF−R1 | +5/8 | +1/12 | +2 / +2 | +3 | +1216.1 | +283.4 | +23,892 | +0 / +0.0 | +0 / +0 / -3 / -5 / +0 | +6 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T03 | R1 (cap stop) | 0/8 | 0/12 | 1 / 0 | 0 | 912.8 | 0.0 | 30,195 | 195 / 0.0 | 0 / 1 / 0 / 0 / 0 | 0 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T03 | NF | 8/8 | 1/12 | 3 / 3 | 0 | 467.3 | 365.2 | 12,731 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T03 | WF | 8/8 | 1/12 | 3 / 3 | 3 | 182.5 | 371.6 | 3,497 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T03 | WF−NF | +0/8 | +0/12 | +0 / +0 | +3 | -284.8 | +6.3 | -9,234 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +0 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T03 | WF−R1 | +8/8 | +1/12 | +2 / +3 | +3 | -730.3 | +371.6 | -26,698 | -195 / +0.0 | +0 / -1 / +0 / +0 / +0 | +6 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T04 | R1 | 7/8 | 1/12 | 1 / 1 | 0 | 1158.0 | 119.2 | 29,026 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 2 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T04 | NF | 7/8 | 1/12 | 3 / 3 | 0 | 374.3 | 351.1 | 8,051 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T04 | WF | 8/8 | 2/12 | 3 / 3 | 3 | 1465.7 | 347.4 | 42,746 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T04 | WF−NF | +1/8 | +1/12 | +0 / +0 | +3 | +1091.4 | -3.8 | +34,695 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +0 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T04 | WF−R1 | +1/8 | +1/12 | +2 / +2 | +3 | +307.7 | +228.1 | +13,720 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +4 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T05 | R1 | 7/8 | 1/12 | 1 / 1 | 0 | 731.0 | 117.5 | 22,634 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 2 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T05 | NF | 7/8 | 1/12 | 3 / 3 | 0 | 657.3 | 348.0 | 17,325 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T05 | WF | 7/8 | 1/12 | 3 / 3 | 3 | 1591.7 | 352.0 | 39,084 | 0 / 0.0 | 0 / 0 / 0 / 0 / 0 | 6 / 0 / 0 | [Round ledger](../provenance/public_rounds_T01_T05.json) |
| T05 | WF−NF | +0/8 | +0/12 | +0 / +0 | +3 | +934.4 | +4.0 | +21,759 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +0 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
| T05 | WF−R1 | +0/8 | +0/12 | +2 / +2 | +3 | +860.7 | +234.4 | +16,450 | +0 / +0.0 | +0 / +0 / +0 / +0 / +0 | +4 / +0 / +0 | [Pair ledger](./tables/table_H1_data.json) |
<!-- END H1 -->

The formal batch used 362,967 output tokens and 23,359.4 s of wall time, including 13,840.8 s of agent and tool time, 3,873.4 s of public evaluation and 2,984.5 s of blind evaluation. The evaluation ledger records 60 public approvals, zero human debugging prompts and zero human candidate source edits. Monetary cost was unavailable in the usage records. T02 Round 1 and NF had failures at macOS IPC execution and PNG assertions. The T03 first round froze without a compliant submission after a token-cap stop (30,195 recorded tokens). [Cost and stage ledger](./tables/table_H1_data.json) · [T02 round evidence](../provenance/public_rounds_T01_T05.json)

## H.4 · Same-package activation and rollback

T02’s third WF submission (`0.4.0-mvp.17`) was the lowest-numbered eligible trial endpoint at 8/8. We compared in-session activation (A) against installing the same signed package and restarting to load it (B), with a restored baseline snapshot before each attempt. The frozen order used five AB and five BA pairs with a 120 s observation limit. A measures renderer monotonic time from market IPC submission until the target version, generation and capability registration are observable. B adds market installation IPC time and controller-observed time from install receipt through restart to readiness. The install IPC may activate the candidate before restart, and B requires readiness after restart. First-figure timing runs to the first figure receipt, with acceptance contingent on independent PNG, CSV and binding checks. The replay used zero model turns. [Candidate and SHA-256](./tables/table_H2_summary.json)

Both paths reached readiness and produced a correct first figure in all ten attempts, preserved the original chart and its bindings, and closed the version evidence. Both recovered the original Codex thread. Path A retained the renderer session and main PID in all ten attempts and advanced the generation from 1 to 2. Path B retained neither the original renderer session nor the PID in any attempt. All five approved faulty-package attempts intercepted the fault at candidate activation, restored the signed baseline, read back the prior figure and bindings and completed a verified call in the original thread, renderer session and PID within the same observation limit. The public summary records two setup failures. The successful preflights and setup failures are outside the five measured attempts. [A/B receipts](./tables/table_H2_summary.json)

### Table H2 · Runtime update and rollback

Latency values are in seconds. Summary cells show medians and ranges. The paired differences are computed before rounding. Readiness or recovery failures and timeouts are counted over all formal attempts. For B, thread retention means the original persisted Codex thread was recovered following restart. In per-attempt records, Y and N denote yes and no, the evidence cell links to the public measurements and archived receipt digests, and paired cells are ordered A / B. The rollback recovery endpoint includes validation of the restored correct call and version evidence. [Consolidated measurements](./tables/table_H2_summary.json)

<!-- BEGIN H2 -->
**H2a · Summary**

| Path | Attempts | Ready / recovered | Failures / timeout | First correct call | Ready / recovery s | First figure s | Same Codex thread | Same renderer | Same PID | Old binding | Version evidence | In-session evolution | Fault intercepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A · In-session | 10 | 10/10 | 0 / 0 | 10/10 | 0.932 [0.923, 0.964] | 10.947 [10.883, 11.436] | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | — |
| B · Restart + load | 10 | 10/10 | 0 / 0 | 10/10 | 30.973 [30.627, 31.729] | 40.946 [40.601, 41.653] | 10/10 | 0/10 | 0/10 | 10/10 | 10/10 | 0/10 | — |
| A−B paired | 10 | — | — | — | −30.032 [−30.793, −29.662] | −29.947 [−30.218, −29.653] | — | — | — | — | — | — | — |
| Controlled rollback | 5 | 5/5 | 0 / 0 | 5/5 | 11.148 [11.106, 11.619] | — | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | — | 5/5 |

**H2b · All ten counterbalanced pairs**

| Pair | Order | Ready s A / B | First figure s A / B | A−B ready s | A−B first figure s | Ready A / B | Correct A / B | Thread A / B | Renderer A / B | PID A / B | Old binding A / B | Evidence closed A / B | In-session success A / B | Public evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | BA | 0.925 / 30.862 | 10.947 / 40.806 | −29.937 | −29.860 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 2 | BA | 0.923 / 31.100 | 10.893 / 41.008 | −30.177 | −30.115 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 3 | AB | 0.926 / 30.687 | 10.951 / 40.801 | −29.761 | −29.850 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 4 | AB | 0.925 / 30.950 | 10.883 / 40.974 | −30.025 | −30.091 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 5 | BA | 0.933 / 31.010 | 10.969 / 40.928 | −30.077 | −29.960 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 6 | BA | 0.934 / 31.027 | 10.940 / 40.964 | −30.093 | −30.024 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 7 | AB | 0.930 / 30.921 | 10.924 / 40.815 | −29.992 | −29.892 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 8 | AB | 0.964 / 30.627 | 10.948 / 40.601 | −29.662 | −29.653 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 9 | BA | 0.936 / 31.729 | 11.436 / 41.653 | −30.793 | −30.218 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |
| 10 | AB | 0.956 / 30.996 | 11.042 / 40.976 | −30.040 | −29.935 | Y / Y | Y / Y | Y / Y | Y / N | Y / N | Y / Y | Y / Y | Y / N | [Pair measurements](./tables/table_H2_summary.json) |

**H2c · All five measured rollbacks**

| Attempt | Intercept stage | Baseline ready s | Recovery s | Intercepted | Baseline restored | Correct call | Old binding | Same thread | Same renderer | Same PID | Version evidence | Success | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rollback-01 | candidate_activation_apply | 1.131 | 11.417 | Y | Y | Y | Y | Y | Y | Y | Y | Y | [Rollback measurements](./tables/table_H2_summary.json) |
| rollback-02 | candidate_activation_apply | 1.131 | 11.120 | Y | Y | Y | Y | Y | Y | Y | Y | Y | [Rollback measurements](./tables/table_H2_summary.json) |
| rollback-03 | candidate_activation_apply | 1.140 | 11.619 | Y | Y | Y | Y | Y | Y | Y | Y | Y | [Rollback measurements](./tables/table_H2_summary.json) |
| rollback-04 | candidate_activation_apply | 1.126 | 11.106 | Y | Y | Y | Y | Y | Y | Y | Y | Y | [Rollback measurements](./tables/table_H2_summary.json) |
| rollback-05 | candidate_activation_apply | 1.135 | 11.148 | Y | Y | Y | Y | Y | Y | Y | Y | Y | [Rollback measurements](./tables/table_H2_summary.json) |
<!-- END H2 -->

## H.5 · Limitations

1. **Amended resource cap.** The project lead increased the Round 1 and per-branch output token budgets from 12,000/18,000 to 30,000/50,000 and the time limits from 20/25 to 25/35 minutes after early token truncations. The original tighter-budget batch is archived for diagnosis. Table H1 reports the revised-cap batch. Native event-based usage can register above a cap by the time interruption completes. [Budget amendment](../provenance/budget_amendment.md)
2. **Batch 1 infrastructure failures.** An empty interruption receipt prevented freezing T01, inherited usage prematurely stopped T02’s branches, missing managed credentials blocked T04 and T05, and the original temporary-root bridge failed its public P04 path preflight. The experimental ledger uses the completed revised batch. The Batch 1 archive retains the measured results and incomplete endpoints.
3. **Single-account isolation.** The project lead authorized a documented residual boundary on a shared host account. Each Codex side passed 15/15 Seatbelt canary checks. The native `executePython` worker still runs under the same account and could reach a concurrent peer workspace or profile and the host Docker socket in isolation tests. The harness ran branches sequentially, tore down each peer before the next, and audited all 56 observed `scientific_figures` calls across 35 turns. It found zero indicator hits and zero unresolved calls. This retrospective audit provides evidence about observed calls, with the same-account residual boundary limiting the isolation claim. [Isolation report](../provenance/isolation_verification_report.md) · [Public tool-call audit](../provenance/tool_payload_audit.json)
4. **Blind replay and absolute scores.** The shared calibration replay fixes the Panel B axis at −1.0 to 1.5 mV, so it clips out-of-range marks. It also lacks the required structured diagnostics for empty inputs and cases where all observations for a known group are invalid. The evaluator registered this limitation for H01, H02, H05, H06, H07, H08 and H11. Absolute hidden scores reflect the shared replay as well as the candidate’s behavior, and small paired gains are specific to the tested harness. [Calibration replay source](../scripts/calibration_plot.py) · [Registered blind limitations](./tables/blind_eval_summary.json)

The study covers one modular capability on the frozen release configuration. The historical signed baseline’s exact source commit remains unverified. The timed renderer replay isolates loading and execution on the host. The model-driven feasibility probe complements it with a separate observation of the agent workflow. [Phase 0 report](../provenance/phase0_probe_report.md) · [Stage C methods](./tables/table_H2_summary.json)

## H.6 · Data and code availability

The public materials include the synthetic calibration data, reference calculation, frozen scenario specifications, per-round public verdicts, blind verdicts and commitments, timing measurements, Phase 0 figures and the selected plotting-plugin patch. The independently held blind inputs and expected outputs remain sealed. Public ledgers retain measurement and verdict fields, with digests where applicable for the archived receipts. The [reproduction guide](../README.md#reproduce-the-public-results) describes the standalone checks.

[Phase 0 evidence index](../provenance/phase0_log_index.md) · [Frozen protocol](../provenance/frozen_protocol.md) · [Sealed commitments](../provenance/sealed_commitments.json) · [Public rounds](../provenance/public_rounds_T01_T05.json) · [Blind batch](./tables/blind_eval_summary.json) · [Selected candidate patch](../provenance/T02_winning_candidate_source.patch) · [H2 data](./tables/table_H2_summary.json) · [Figure code](../scripts/plot_figure_H2.py) · [Delivery verifier](../scripts/verify_suite.py)
