# Build Instructions

## Prerequisites

- Python 3.12
- `uv` installed
- Development dependencies synchronized with `uv sync --locked`, including pinned `pytest-cov` and Playwright; install Chromium with `uv run playwright install chromium` before the full suite
- `OLLAMA_API_KEY` in a git-ignored `.env` file for live model interactions; package build and automated tests do not require it
- Network access only when resolving uncached locked dependencies or calling live sources/model endpoints

## Build Steps

### 1. Install and synchronize locked dependencies

```powershell
uv sync --locked
```

### 2. Build the package

```powershell
uv build
```

### 3. Audit dependencies

```powershell
uv run --with pip-audit==2.10.1 pip-audit
```

The pinned scanner audits `uv.lock` against published vulnerability advisories. The GitHub Actions workflow runs this check on pushes and pull requests.

### 4. Verify

The build should exit successfully and create wheel and source archive files under `dist/`. The project pins direct runtime and development dependencies in `pyproject.toml` and locks transitive dependencies in `uv.lock`.

## Troubleshooting

- If dependency resolution reports a lock mismatch, inspect the dependency change and regenerate the lock only when `pyproject.toml` was intentionally changed.
- If Python is not 3.12, install/select Python 3.12 and rerun `uv sync --locked`.
- If a live demo reports a missing API key, copy `.env.example` to the ignored `.env` file and set `OLLAMA_API_KEY`; never commit the key.
