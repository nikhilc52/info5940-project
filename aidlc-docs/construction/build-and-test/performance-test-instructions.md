# Performance Test Instructions

## Applicability

No load-test harness or numeric UI/API throughput target is defined for this local prototype. The approved model-operation budgets remain under 30 seconds for quick lookup and quiz generation, under 180 seconds for a full plan, and the separately approved reviewer sub-budget. Those budgets include hosted inference/source work and should not be interpreted as local HTTP-only targets.

## Automated Local Measurement

Run `uv run pytest -s tests/performance` to print the median and p95 of 30 in-process `/api/chat` requests with a synthetic immediate agent. The test also records both values as pytest properties for JUnit reports. It asserts valid responses but has no latency pass/fail threshold because no local HTTP target was approved. It excludes browser rendering, public-source retrieval, and Ollama Cloud. The `performance` marker is registered and the test runs in the normal full suite.

## Manual Timing

Use synthetic prompts and record elapsed time for a simple lookup, quiz generation, and a full plan. Record whether latency came from the local UI, public source retrieval, or hosted Ollama inference when observable. Do not run concurrent load against Cornell sources or the hosted model as part of this local stage.

Keep live-model timing to targeted manual runs because hosted calls consume the project's limited API budget and response times vary. The automated local measurement does not verify the end-to-end hosted-operation budgets.

## Status

The user reports completing the documented manual timing checks and that all passed. No elapsed-time measurements were supplied, so no numeric hosted-operation timing results are recorded. Automated concurrent load testing remains omitted per the approved [Technical Environment](../../inception/requirements/technical-environment.md), which specifies no load testing because this app serves one local user.
