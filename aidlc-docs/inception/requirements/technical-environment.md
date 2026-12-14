# Technical Environment: Course AIdvisor Application

## Project Technical Summary

- **Project Name**: Course AIdvisor
- **Project Type**: Greenfield
- **Primary Runtime Environment**: The app runs on each team member's laptop (FastAPI plus local session/data services); Unit 3 calls hosted Ollama Cloud `gemma4:31b` over HTTPS.
- **Cloud Provider**: Ollama Cloud is used only for hosted inference; the application itself is not deployed to the cloud.
- **Target Deployment Model**: Local processes started from the command line. There are no containers, VMs, or serverless functions, and setup is a documented install and run command sequence.
- **Team Size**: 5 university student developers
- **Team Experience**: Very experienced with Python and basic web/API development. Limited prior experience with agentic LLM techniques (tool calling and chatbot interfaces), which we were introduced to in class.

## Programming Languages

### Required Languages

| Language | Version | Purpose | Rationale |
|----------|---------|---------|-----------|
| Python | 3.12.x | FastAPI app/server, agent loop, tool wrappers for roster, CU Reviews, and catalog APIs, requirements encoding, and tests | Team expertise and existing Python services keep backend development consistent |

### Permitted Languages

| Language | Conditions for Use |
|----------|-------------------|
| HTML / CSS / JavaScript | Local static UI pages, styling, chat interaction, and same-origin calls to FastAPI. Use browser-native controls; no frontend framework or build pipeline is required. |
| Bash/POSIX shell | Setup and run scripts only. Keep scripts short and documented. A local model download is not required. |
| JSON/YAML | Data formats (not programming languages) for the test fixtures |


### Prohibited Languages and Frameworks

| Language | Reason |
|----------|--------|
| TypeScript and JavaScript frontend frameworks (React, Vue, etc.) | The two fixed demo pages need precise local markup and styling, not a compiled frontend framework. Use small, readable vanilla JavaScript files. |

## Frameworks and Libraries

### Package Manager

| Tool | Version | Purpose | Rationale |
|------|---------|---------|-----------|
| uv | Latest stable | Dependency management, virtual environments, Python version management, and running commands | Fast, one tool for installs and environments, and a lockfile gives every teammate identical dependencies on macOS, Windows, and Linux |

- **Dependency file**: `pyproject.toml` lists direct dependencies, with exact versions pinned. `uv.lock` is committed so every teammate gets the same environment.
- **Python version**: Python 3.12 is pinned in `.python-version`, and `uv` installs it if it is missing.
- **Setup**: `uv sync --locked` creates `.venv` and installs the locked runtime and development dependencies.

### Required Frameworks

| Framework/Library | Version | Domain | Rationale |
|-------------------|---------|--------|-----------|
| FastAPI | 0.167.0 | Local web UI/API server | Serves local static pages and typed same-origin endpoints while calling the existing agent facade in-process |
| Uvicorn | 0.56.0 | Local ASGI server | Runs FastAPI on loopback for the local demo |
| Pydantic | 2.12 | Data models and validation | Validates API responses, tool arguments, and requirement files, which prevents bad data reaching the agent |
| httpx | 0.28.1 | HTTP client | Used by the roster, CU Reviews, and Ollama Cloud chat client, with timeouts and mockable requests |
| curl_cffi | 0.17.1 | Catalog HTTP client | Retrieves allow-listed Cornell catalog pages using the project's configured browser impersonation; catalog parsing remains deterministic |
| pytest | 9.2 | Unit and integration testing | Standard Python test runner, with fixtures for mocked API responses |
| Playwright | 1.66.0 | Browser test tooling | Drives both local FastAPI page shells in headless Chromium with a fake agent; development-only dependency |

### Preferred Libraries

| Library | Purpose | Use When |
|---------|---------|----------|
| Beautiful Soup 4 (with lxml) | HTML parsing | Extracting program requirements from the Cornell catalog pages |
| respx | Mocking httpx calls | Unit tests for API tool wrappers, so tests never call Cornell or CU Reviews |
| Hypothesis | Property-based testing; approved development dependency alongside pytest by the team during Unit 1 NFR Requirements | Testing selected pure parsing, filtering, and catalog coverage invariants where generated inputs add value or example-based tests are difficult; retain example-based tests for known source shapes and business-critical behavior |

### Prohibited Libraries

| Library | Reason | Alternative |
|---------|--------|-------------|
| Standalone `requests`, aiohttp | Additional general-purpose HTTP clients would split mocking and error handling | `httpx` for JSON APIs and the fixed hosted-model endpoint; `curl_cffi` for Cornell catalog HTML retrieval |
| Selenium for public-source retrieval | Browser automation is unnecessary for these source adapters | `curl_cffi` with Beautiful Soup for catalog HTML; typed HTTP clients for supported APIs. Playwright is used only for local UI tests. |
| OpenAI, Anthropic, or other hosted-LLM SDKs | Unplanned vendor lock-in or API key spending is not allowed | Fixed-host Ollama Cloud requests through `httpx` |
| unittest (as the test runner), nose | Mixed test styles make tests harder to read and maintain | pytest |

### Library Approval Process

- Any library not on the required or preferred lists must be proposed in the team chat or at a team session with its purpose and why a listed library will not work.
- A majority of the five members approves it. The approval is recorded in the AI-DLC workflow, and the library is added to the dependency file with a pinned version.
- No additional library is approved for this model change. Future dependency proposals should disclose any required API keys, paid tiers, or cloud accounts for team review.

## Cloud Environment

### Cloud Provider
- **Primary Provider**: Ollama Cloud for inference only. The product application and UI run locally and are not deployed to a cloud provider.
- **Account Structure**: Ollama Cloud account/API key is required for hosted inference. Each developer configures a server-side `OLLAMA_API_KEY`; students do not sign in, and the key is not shared or committed.
- **Regions**: Determined by Ollama Cloud; the project does not select or operate the inference region.

**How it runs locally**: A FastAPI/Uvicorn process bound to `127.0.0.1` serves local HTML/CSS/JavaScript and same-origin chat endpoints. Request handlers call the Python agent facade in-process. The agent calls hosted `gemma4:31b` at Ollama Cloud over HTTPS and approved Cornell/CU Reviews sources. No public or LAN-facing listener is used.

### Service Allow List
Only these local components and external endpoints may be used without approval.

| Service | Approved Use Cases | Constraints |
|---------|-------------------|-------------|
| Ollama Cloud API | Hosted `gemma4:31b` for conversation, tool selection, quiz generation, and advisory review | HTTPS to `ollama.com`; API key is server-side only; task-relevant student context may be transmitted |
| FastAPI/Uvicorn (local server) | Serve two demo pages and typed chat/quiz endpoints | Bind only to `127.0.0.1`; start from one of two clearly labeled commands; do not enable CORS or expose the server to the LAN |
| Cornell Class Roster API | Live course data | Public, read-only, no login. Respect rate limits |
| CU Reviews endpoints (`get-by-info`, `get-reviews`) | Course and instructor ratings and reviews | Public, read-only, no login. |
| Cornell Programs Catalog | Source for program requirements | Public pages only. |

### Service Disallow List

| Service | Reason | Alternative |
|---------|--------|-------------|
| Any cloud provider (AWS, Azure, GCP) | Not needed, since the product only has to run locally, and it adds cost and setup | Local processes on a laptop |
| Other hosted LLM APIs | Only Ollama Cloud `gemma4:31b` is approved; no other provider/model is permitted without team review. | Ollama Cloud API |
| Hosting and deployment platforms (Heroku, Vercel, Docker registries) | Hosting is out of scope | Run locally for demos |
| Services requiring a Cornell login or credentials | Out of scope and a security risk | None. Features that need a login are excluded |

### Service Approval Process

- Any service not on the allow list must be proposed in the team chat or at a team session with its purpose and why a listed service will not work.
- A majority of the five members approves it. The approval is recorded in the AI-DLC workflow.
- Aside from the already approved Ollama Cloud inference service, new services must not require API keys, paid tiers, or cloud accounts without separate team approval.

## Security Requirements

### Authentication and Authorization
- **Student Authentication Method**: None. The app runs locally for one user at a time, and students have no accounts or logins. The developer configures the Ollama Cloud API key server-side; the app never asks for, accepts, or stores Cornell credentials.
- **Authorization Model**: Not applicable. All data the app reads is public, read-only, and fetched without a login.
- **Token Format**: The local UI creates a fresh 256-bit opaque random base64url per-tab session token with `crypto.getRandomValues` solely to address anonymous transient state. Separately, the Ollama API key is read only by the server from `OLLAMA_API_KEY`; it is not an account credential for students and is never sent to browser code or logs.
- **Session Management**: One anonymous local session per browser tab/page instance, held in FastAPI process memory only. Student profile, conversation, plan, quiz packet/key/rubric, and answers are discarded on explicit end/reset, a best-effort `pagehide` signal, or process exit; an idle-session expiry of 30 minutes is the cleanup fallback. Reload starts a clean session. The browser does not persist student content or the session token.

### Secrets Management
- **Secrets Storage**: Hosted inference requires a server-side Ollama API key. Store `OLLAMA_API_KEY` and non-secret model configuration in a git-ignored `.env` file; never expose the key to browser code or logs.
- **Rotation Policy**: Rotate or revoke each developer's Ollama API key through the provider when needed; no project-wide key rotation schedule is defined.
- **Access Policy**: Each developer uses their own local configuration. Keys are never shared in chat, issues, or commits.
- **Prohibited Practices**:
  - No secrets, keys, or credentials in source code, committed config, test fixtures
  - No Cornell passwords or NetIDs requested, stored, or logged
  - No shared credentials across teammates
  - No committed `.env` files (enforced by `.gitignore`)

### Data Protection
- **Encryption in Transit**: HTTPS (TLS 1.2+) for Cornell, CU Reviews, and Ollama Cloud endpoints, with certificate verification left on in `httpx`. Browser-to-FastAPI traffic stays on loopback; app-to-cloud requests use HTTPS, and the web server is not exposed to the network.
- **PII Handling**: The only student-provided data is academic information (major, minors, interests, completed courses, career goals). Students are told not to enter names, NetIDs, or other identifiers. The app does not ask for them and never logs student chat contents. Only task-relevant context is sent to Ollama Cloud for inference; no student data is sent to public-source adapters.
- **Data Classification**: Course roster, review, and catalog data is Public. Student chat input is Confidential, held in active session memory locally, and limited to task-relevant transmission to Ollama Cloud for inference.

### Security Compliance Framework

- **Framework chosen**: OWASP Top 10 (2021), plus the OWASP Top 10 for LLM Applications as a supplement for the agent's prompt and tool risks.
- **Rationale**: The product is a local web application that calls approved external APIs and processes untrusted text (review content and user input) through an LLM that can call tools. OWASP Top 10 is the standard for web applications, and the LLM supplement covers risks specific to agents.

## Testing Requirements

### Test Strategy Overview
| Test Type | Required | Coverage Target | Tooling |
|-----------|----------|----------------|---------|
| Unit Tests | Yes | 80% line and 70% branch coverage for deterministic Units 1–3 code; Unit 4 has no separate numeric target | pytest, pytest-cov, `scripts/check_coverage.py` |
| Cross-Module Checks | Dedicated integration suite plus selected unit-suite checks | Typed source result through fixed-tool dispatch to plan validation; in-process session, chat, and quiz workflows with a fake agent; no claim that every tool is exercised end to end | pytest; `tests/integration/`, `respx`/HTTPX mocks, and scripted model responses |
| End-to-End Tests | Automated local browser workflows with a fake agent; targeted manual hosted-model checks | Both Unit 4 page shells, chat, citations, quiz, reset, and bounded errors; no automated live-model answer-quality claim | `tests/browser/` with Playwright Chromium and FastAPI; manual browser review with configured hosted Ollama Cloud `gemma4:31b` |
| LLM Scenario Inventory | Yes; inventory only | Maintain at least 15 scenario descriptions. The automated check verifies inventory size and representative categories; it does not evaluate model responses or calculate success metrics. | pytest inventory check in `tests/unit3/test_local_model_scenarios.py` |
| Contract Tests | No | Not applicable. There are no inter-service APIs. External API response shapes are checked with fixtures and Pydantic models | Pydantic |
| Performance Tests | Local-only automated timing plus targeted manual hosted timing; no load-test suite | Local median/p95 reporting without a pass/fail threshold; manual checks against hosted-operation budgets | `tests/performance/`; documented manual timing checks |
| Security Checks | Yes | Dedicated HTTP-boundary regression suite plus input/tool validation and credential/error redaction checks; documented manual data-handling review. No dedicated prompt-injection test or secret-scanning tool is present. | `tests/security/`, other pytest checks, manual security instructions, and `pip-audit` |

### Unit Testing Standards
- **Coverage Minimum**: 80% line coverage and 70% branch coverage for deterministic code (tool wrappers, validators, etc.). LLM output quality is not measured by coverage; the current project has a scenario inventory and manual smoke checks, but no automated hosted-model evaluator.
- **Mocking Policy**: Mock external dependencies: the Ollama client and all HTTP calls to Cornell and CU Reviews. Do not mock internal logic such as the requirement matcher or plan validator.
- **Naming Convention**: Files are `test_<module>.py` and functions are `test_<unit>_<behavior>_<condition>`, for example `test_check_prerequisites_flags_missing_course`.
- **Test Location**: Unit tests are under `tests/unit1/` through `tests/unit4/`; dedicated suites are under `tests/browser/`, `tests/integration/`, `tests/performance/`, and `tests/security/`. Recorded public source responses are under `tests/fixtures/public_sources/`.

### Integration Testing Standards
- **Scope**: The dedicated `tests/integration/` suite checks a typed source result through fixed-tool dispatch into deterministic validation and in-process Unit 4 chat/quiz/session workflows. Unit suites also cover source adapters with mocked HTTP, orchestration with scripted model responses, and planning. The tests do not demonstrate every tool end to end.
- **Environment and cost**: Automated tests run locally without live credentials; external HTTP is mocked with `respx`/HTTPX and model responses are scripted. This keeps CI deterministic and inexpensive. Live-model checks are separate, targeted manual runs because each call consumes the project's limited API budget and outputs can vary. The automated suite does not establish live-model answer quality.
- **Data Management**: Fixtures in `tests/fixtures/` hold recorded roster responses, CU Reviews responses, and sample program requirements. Fixtures are version-controlled, contain only public data, and are refreshed deliberately, not automatically. Tests do not share mutable state.

### End-to-End Testing Standards
- **Automated coverage**: `tests/browser/` runs headless Chromium against the real local FastAPI server with a fake agent, covering both page shells and core chat/quiz/session behavior. `tests/integration/` checks in-process API workflows; `tests/unit4/test_web_boundary.py` checks selected HTTP/session security boundaries using ASGI transport. None of these tests call the hosted model.
- **Manual coverage**: Follow the Unit 4 smoke scenarios in `aidlc-docs/construction/build-and-test/integration-test-instructions.md`. The user reports that these browser/hosted-model checks passed; this checks expected behavior without producing per-scenario quality scores.
- **Data-testid Requirements**: Stable selectors on the chat, reset, quiz, and submit controls support browser automation.

### LLM Evaluation Testing Standards
- **Scenario inventory**: The current 19-case checklist is in `tests/unit3/test_local_model_scenarios.py`. Ordinary pytest checks that at least 15 descriptions exist and that quiz-evidence and advisory non-interference topics are represented; it does not call Ollama.
- **Evaluation status**: There is no hosted-model evaluator, structured per-scenario prompt/expected-result dataset, or automated metric scoring in the repository. Targeted live-model smoke checks are documented in the integration instructions and reported as passing by the user. They verify expected behavior but do not establish measured answer-quality rates; limiting live calls reflects the project's API budget and output variability.

### Security Testing Standards
- **Automated checks present**: `tests/security/` covers Host/Origin rejection, body/schema bounds, expired sessions, processing locks, and loopback launch configuration. Unit tests also cover invalid/unregistered tool calls and sanitization/redaction of provider or dispatch error details. These checks are not a prompt-injection test or a comprehensive secret-exposure audit.
- **Manual checks**: Follow `aidlc-docs/construction/build-and-test/security-test-instructions.md` for runtime boundaries, data handling, and visible error/log behavior.
- **Dependency audit**: The GitHub Actions workflow runs `pip-audit` against locked dependencies. This does not scan the repository for embedded secrets.
- **Not present**: There is no dedicated prompt-injection test, automated secret scanner, or penetration-test suite.

### Performance Testing Standards
- **Baseline Requirements**: Lookups under 30 seconds and full multi-semester plans under 180 seconds on a typical team laptop
- **Test Scenarios**: Manual timing checks for a quick lookup, quiz generation, and full plan as described in `aidlc-docs/construction/build-and-test/performance-test-instructions.md`. The user reports the checks passed; no elapsed-time measurements are recorded. No load testing is required because the app serves one local user.
- **Tooling**: `tests/performance/` records local in-process median and p95 latency without an approved pass/fail threshold. Hosted-operation budgets are checked manually in targeted runs; there is no `live_llm` pytest timing marker or automated hosted load harness.

### CI/CD Testing Gates
The project has no deployment pipeline. 

| Pipeline Stage | Required Tests | Failure Action |
|---------------|---------------|----------------|
| GitHub Actions | Locked dependency sync, full pytest suite and coverage gate, package build, and `pip-audit` | Fix the failed gate before merging |
| Manual pre-demo | Configure `OLLAMA_API_KEY`, launch the documented FastAPI demo flows, and complete the browser/hosted-model smoke checks | Resolve failures before the demo; user-reported results are recorded separately from automated results |

## Implemented Component Map

The repository is the source of truth for implementation details. The current product is organized as follows:

| Responsibility | Implemented files |
|---|---|
| Shared contracts and public-source adapters | `src/shared_contracts_and_public_data_foundations/` |
| Deterministic planning, requirement mapping, validation, placement scoring, and review sentiment | `src/aidvisor/planning/` |
| Hosted Ollama Cloud client, typed fixed-tool registry, orchestration, quiz generation, and advisory plan review | `src/aidvisor/agent/` |
| Local FastAPI server, transient session store, static browser shells, and launch modules | `src/aidvisor/ui/web/`, `src/aidvisor/ui/class_roster_demo.py`, and `src/aidvisor/ui/programs_of_study_demo.py` |
| Automated tests and public-source fixtures | `tests/unit1/` through `tests/unit4/` and `tests/fixtures/public_sources/` |

`src/aidvisor/agent/ollama_client.py` sends requests to the fixed `https://ollama.com/api/chat` endpoint with `httpx`; it does not use an Ollama Python SDK or model-selected URL. Model-proposed tool calls are validated and dispatched only through `src/aidvisor/agent/tool_registry.py`. Deterministic plan assembly, requirement mapping, and validation live in the Unit 2 modules under `src/aidvisor/planning/`.

These paths describe the current implementation. The per-unit Functional Design, NFR Requirements, NFR Design, and code-generation summaries remain the authoritative design records; this environment document describes the actual runtime and toolchain.

## Example Code Patterns

These examples follow the current implementation and its actual paths. They are documentation examples, not new application or test files. Sections 1 and 2 form one example; the remaining snippets are independent. Live source/model calls are not executed when validating this document.

### 1. Typical Source Call: Validated Roster Query

Example usage of `CourseQuery` and `search_courses` from `src/shared_contracts_and_public_data_foundations/queries.py` and `src/shared_contracts_and_public_data_foundations/sources/cornell_roster.py`. This function is an illustrative caller, not an additional repository module.

```python
import time

import httpx

from shared_contracts_and_public_data_foundations.contracts import SourceResult
from shared_contracts_and_public_data_foundations.course_models import CourseRecord
from shared_contracts_and_public_data_foundations.queries import CourseQuery
from shared_contracts_and_public_data_foundations.sources.cornell_roster import (
    search_courses,
)


def lookup_courses(query: CourseQuery) -> SourceResult[tuple[CourseRecord, ...]]:
    deadline = time.monotonic() + 30.0
    with httpx.Client(verify=True, follow_redirects=False) as client:
        return search_courses(query, deadline=deadline, client=client)


# Invoke only when a live source lookup is intended:
# result = lookup_courses(CourseQuery(term="FA26", subject="INFO"))
# result.data contains validated records; preserve result.citations,
# result.issues, and result.completeness when presenting the result.
```

The adapter owns the fixed endpoint, pacing, bounded retry, response limits, and record parsing. A partial result can contain usable records plus issues; unavailable data must not be presented as a successful lookup. The 30-second budget here is a standalone lookup example; composed workflows must pass their remaining deadline. Catalog refresh uses `curl_cffi` and Beautiful Soup, while conversation-time catalog search reads the reviewed local snapshot.

### 2. Typical Tool Dispatch: Fixed Registry and Typed Arguments

Example using the real registry in `src/aidvisor/agent/tool_registry.py`. This continues the previous example and uses its `lookup_courses` function.

```python
from aidvisor.agent.contracts import ToolCallRequest
from aidvisor.agent.tool_registry import FixedToolRegistry, ToolDefinition

registry = FixedToolRegistry((
    ToolDefinition(
        name="search_courses",
        request_model=CourseQuery,
        dispatch=lookup_courses,
    ),
))

# Schemas are supplied to the model; names and dispatch functions are fixed.
tool_schemas = registry.schemas


def dispatch_proposal(proposal: dict):
    call = ToolCallRequest.model_validate(proposal)
    return registry.dispatch(call)
```

The registry rejects unknown names and validates arguments against the registered Pydantic model before dispatch. It collects nested citations and source issues into the typed tool result. The production factory in `src/aidvisor/agent/application.py` registers the full approved Unit 1/2 tool set; this example restricts the registry to roster lookup. The orchestrator controls workflow deadlines and supplies tool results to subsequent model turns.

### 3. Typical Function: Deterministic Plan Validation

Example caller of `src/aidvisor/planning/contracts.py` and `src/aidvisor/planning/validation.py`. It delegates to the implemented validator rather than maintaining a second simplified rule engine in this document.

```python
from aidvisor.planning.contracts import (
    PlanValidationRequest,
    PlanValidationResult,
)
from aidvisor.planning.validation import validate_plan


def check_supplied_plan(payload: dict) -> PlanValidationResult:
    request = PlanValidationRequest.model_validate(payload)
    return validate_plan(request)
```

The payload contains the planned courses and any supplied prerequisite, forbidden-overlap, structured requirement, and catalog-coverage evidence. The validator returns `failed` for a known violation, `indeterminate` when required evidence is missing or only prose is available, and `passed` when its supplied checks establish no violation or uncertainty. A prerequisite must be completed already or in an earlier semester. The separate hosted Plan Evidence Review Agent cannot overwrite this deterministic result. Generated plans additionally require roster records matching their scheduled terms.

### 4. Typical Hosted Call: Server Configuration and Prompted JSON

Example usage of the existing client in `src/aidvisor/agent/ollama_client.py`. This illustrates the transport boundary; production orchestration supplies its own response schema, evidence, remaining time budget, and subsequent typed validation.

```python
from aidvisor.agent.ollama_client import OllamaClient


async def request_model_text(
    prompt: str,
    response_schema: dict,
    remaining_seconds: float,
) -> str:
    # Reads OLLAMA_API_KEY from the server process environment.
    model = OllamaClient()
    return await model.generate(
        prompt,
        timeout=remaining_seconds,
        schema=response_schema,
    )
```

The client uses `httpx` to post to the fixed `https://ollama.com/api/chat` endpoint with model `gemma4:31b`, a server-side Authorization header, and `stream=False`. It puts the requested JSON schema into the prompt; the transport returns text, so callers still parse and validate it. The orchestrator rejects invalid response contracts and validates tool calls before dispatch. Provider errors become bounded categories such as `unauthorized`, `rate_limited`, or `timeout`. A live call requires a real server-side key; examples and tests contain no real credentials.

### 5. Typical Test: Roster Adapter with Mocked HTTP

Adapted from `tests/unit1/test_roster_adapter.py`. The fixture contains a valid record and a malformed record, so the expected outcome is partial success. If used in that test file, the fixture path below resolves to the existing public-data fixture.

```python
import json
from pathlib import Path

import httpx
import respx

from shared_contracts_and_public_data_foundations.contracts import Completeness
from shared_contracts_and_public_data_foundations.queries import CourseQuery
from shared_contracts_and_public_data_foundations.sources import cornell_roster


@respx.mock
def test_roster_keeps_valid_records_and_reports_malformed_ones():
    fixture_path = (
        Path(__file__).parents[1] / "fixtures/public_sources/roster.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    cornell_roster._last_request = 0.0
    route = respx.get(cornell_roster.API_URL).mock(
        return_value=httpx.Response(200, json=fixture)
    )

    result = cornell_roster.search_courses(
        CourseQuery(term="FA26", subject="INFO"),
        deadline=10**12,
        monotonic=lambda: 1.0,
        sleep=lambda _: None,
    )

    assert route.call_count == 1
    assert [item.course_code for item in result.data] == ["INFO 1200"]
    assert result.completeness == Completeness.PARTIAL
    assert result.issues
```

The mocked route prevents a live Cornell request. The injected clock and sleep avoid timing delays; resetting source pacing keeps the example isolated. The existing test suite also covers expired deadlines, bounded retry, oversized responses, and invalid envelopes. Hosted-client tests in `tests/unit3/test_ollama_client.py` use `httpx.MockTransport` and placeholder credentials to check request formatting and provider failures.

### 6. Local UI Composition

Equivalent server composition to `src/aidvisor/ui/web/launcher.py`, omitting its automatic browser opening. Normal users should use the launch commands in the README.

```python
import uvicorn

from aidvisor.ui.web.app import create_app


def start_local_demo() -> None:
    # OLLAMA_API_KEY must already be set in the server environment.
    app = create_app("class-roster")
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8765,
        workers=1,
        log_level="warning",
        access_log=False,
    )
```

`create_app` composes the agent and process-memory session store. The browser uses same-origin session/chat/quiz routes; server routes enforce the Host/Origin and session-token checks before invoking the agent. Chat handlers pass the active conversation snapshot to `AgentApplication.respond`. The Programs of Study shell uses `create_app("programs-of-study")` and shares the same backend behavior.
