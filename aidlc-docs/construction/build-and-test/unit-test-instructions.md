# Unit Test Instructions

## Run Full Automated Suite

After `uv sync --locked`, install the browser used by `tests/browser` once with `uv run playwright install chromium` (CI uses `uv run playwright install --with-deps chromium`). No Ollama key is needed.

```powershell
uv run pytest --hypothesis-seed=20261212 --cov=shared_contracts_and_public_data_foundations --cov=aidvisor.planning --cov=aidvisor.agent --cov-branch --cov-report=term --cov-report=json:.coverage-report.json
uv run python scripts/check_coverage.py .coverage-report.json
```

This runs the complete project suite, including browser, integration, local performance, security, and Unit 4 tests, with a reproducible Hypothesis seed. `pytest-cov` records branch coverage for Units 1–3; the checker enforces their approved minimums of 80% line and 70% branch coverage. Tests run without live API credentials; model and source interactions use fakes or HTTP mocks so CI stays deterministic and inexpensive. Live-model checks are separate and targeted because they consume the project's limited API budget and model output can vary. The automated suite does not establish live-model answer quality; documented manual smoke tests check expected behavior. Review both the pytest and coverage summaries before treating the build as verified.

## Coverage

Coverage thresholds are defined in the approved requirements and enforced by `scripts/check_coverage.py`: at least 80% line and 70% branch coverage for deterministic code in Units 1–3. Unit 4 has no separate numeric coverage target in its approved NFR artifacts.

## Unit 4 Coverage Note

`tests/unit4` covers session isolation, expiry and clearing invariants, security headers, disabled API documentation, missing-session rejection, and foreign-Origin rejection. `tests/integration` covers in-process chat and quiz workflows with a fake agent. `tests/browser` drives real Chromium against FastAPI with the same synthetic boundary. Hosted-agent chat and quiz flows still lack automated live-model end-to-end coverage.
