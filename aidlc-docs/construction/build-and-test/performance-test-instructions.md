# Performance Test Instructions

## Applicability

No load-test harness or numeric UI/API throughput target is defined for this local prototype. The approved model-operation budgets remain under 30 seconds for quick lookup and quiz generation, under 180 seconds for a full plan, and the separately approved reviewer sub-budget. Those budgets include hosted inference/source work and should not be interpreted as local HTTP-only targets.

## Manual Timing

Use synthetic prompts and record elapsed time for a simple lookup, quiz generation, and a full plan. Record whether latency came from the local UI, public source retrieval, or hosted Ollama inference when observable. Do not run concurrent load against Cornell sources or the hosted model as part of this local stage.

## Status

The user reports completing the documented manual timing checks and that all passed. No elapsed-time measurements were supplied, so no numeric timing results are recorded. Automated load testing is intentionally omitted per the approved [Technical Environment](../../inception/requirements/technical-environment.md), which specifies no load testing because this app serves one local user.
