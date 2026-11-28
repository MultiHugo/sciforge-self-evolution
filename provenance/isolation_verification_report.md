# Evaluator isolation verification

The evaluator generated and sealed the hidden inputs and expected results in its isolated Docker volume. A positive canary confirmed access inside the evaluator. The score batch verified the hidden-file commitments after endpoint freezing and used one common hidden set. [Sealed commitments](sealed_commitments.json) · [Blind evaluation results](../outputs/tables/blind_eval_summary.json)

| Boundary check | Recorded result |
| --- | --- |
| Restricted Codex sessions A and B | Both passed all 15 registered Seatbelt canary checks, with the intended project workflow available. |
| Actual native plotting worker | Plotting succeeded. The worker shared the host account and could access a concurrent peer workspace or profile and the host Docker socket during isolation testing. |
| Formal branch scheduling | The project lead accepted the residual boundary with sequential branch runs and peer teardown before the next branch. |
| Retrospective tool-call review | 56 observed scientific-figures calls across 35 turns, with 0 indicator hits and 0 unresolved calls. |

The canary evidence covers the tested Codex boundary. The observed native-worker reach limits the isolation claim. The tool-call audit records the scope and observations of the formal batch. [Tool-call audit](tool_payload_audit.json) · [Frozen protocol](frozen_protocol.md)
