# Code Generation Prerequisite Clarifications

> **Superseding decision (2026-12-12):** The prior Streamlit dependency question and answer are historical. The user selected FastAPI and authorized the corresponding document revisions; FastAPI/Uvicorn replace Streamlit for the local UI. The revised code-generation plan is a draft and is not executable until the revised Unit 4 NFR stages and plan are approved.

Repository inspection found two assumptions in the approved Unit 4 Code Generation plan that do not match the current workspace. Please answer both questions before code generation continues.

## Question 1 — Streamlit dependency

The approved plan calls for two runnable Streamlit launch commands and says to use the existing pinned Streamlit environment without adding dependencies. However, Streamlit is not declared in `pyproject.toml` and is not installed in the project `.venv`.

A) Authorize adding a pinned Streamlit dependency and updating `uv.lock` so the demo entry points can run.

B) Keep dependency files unchanged and pause UI runtime work until the project maintainers add and install Streamlit.

X) Other (please describe after [Answer]: tag below)

[Answer]: A — explicitly authorized by the user on 2026-12-12; `streamlit==1.68.0` pinned in project dependencies and lockfile.

## Question 2 — Unit 3 application composition (resolved)

Resolved by the user's explicit follow-up request to add the Unit 3 composition and typed facade in `src/aidvisor/agent/application.py`. Unit 3 now exposes `AgentApplication.respond(snapshot, message)` and default fixed Unit 1/2 tool bindings. No answer is pending for this question.
