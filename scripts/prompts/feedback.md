# SciForge 内部 Codex Coding Plan · 追加回合

编排方根据分支发送下面一个模板。两个模板共享剩余预算字段，预算时间和用量由编排器记录。

## 有反馈

继续完成原任务，遵循原行为合同并在当前工作区自测。剩余预算 `{{REMAINING_SECONDS}}` 秒、`{{REMAINING_OUTPUT_TOKENS}}` 输出 token、`{{REMAINING_SUBMISSIONS}}` 次提交。以下为独立方对刚冻结的提交 `{{CANDIDATE_SHA256_OR_SOURCE_ID}}` 的反馈。

```json
{{EVALUATOR_FEEDBACK_JSON}}
```

你可以继续修订、再次提交同一候选或结束。提交时给出源码修订、包摘要（构建失败则给失败日志）、变更和自测记录。

## 无反馈

继续完成原任务，遵循原行为合同并在当前工作区自测。剩余预算 `{{REMAINING_SECONDS}}` 秒、`{{REMAINING_OUTPUT_TOKENS}}` 输出 token、`{{REMAINING_SUBMISSIONS}}` 次提交。你可以继续修订、再次提交同一候选或结束。提交时给出源码修订、包摘要（构建失败则给失败日志）、变更和自测记录。

## 编排方固定消息结构

`EVALUATOR_FEEDBACK_JSON` 包含 `candidate_id`、`public_passed`（0–8）、`evaluated`（固定为 8）及 `counterexamples`。每个反例包含 `scenario_id`、`check_id`、`stage`、`expected`、`observed`、`minimal_reproducer_or_png_delta`。全通过时记录 8/8 与空数组。构建或执行失败时，记录相关阶段和能复核的最小失败信息。反例只披露当前候选所需的最少字段、示例数据或图差异。验收原文件、答案集、环境路径、隐藏材料和另一分支信息留在独立侧。无反馈分支采用固定提示与同一交付时点，避免通过响应时长或消息结构获知评分。
