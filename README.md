# Course AIdvisor

### Team

- Aarnav Arni (aa2992)
- Hope Best (hmb95)
- Nikhil Chinchalkar (nsc49)
- Zhalae Daneshvari (zwd3)
- Shaurya Hemrajani (sh2786)

We use OpenAICodex (v0.169.0) with ChatGPT 6 Luna (varying degrees of effort) as our AI Coding Agent. As instructed in the handout, we use the AI-DLC version (v1.0.1).

---

### Course AIdvisor is an LLM-powered academic advising agent for Cornell students. It interviews a student about their major, interests, and background, retrieves real course roster, review, and program-requirement data through tool calls, and produces a cited, multi-semester course plan with the reasoning behind each choice.

For Cornell students, course planning is extremely challenging. Students are forced to navigate a somewhat archaic course roster page that makes it hard to ensure forbidden overlaps are avoided, prerequisites are met, and interests are met. For freshmen especially, developing a multi-semester course plan that takes into account which semester classes are offered, which course path should be followed to develop the skills required for upper-level classes, all while picking up multiple minors (or potential other majors), is something that can take hours. An LLM is an extremely appropriate way to solve this problem: by acting as a personal advisor (AIdvisor), and supplied with information about each program, course roster, and course reviews, the AIdvisor can perform an advising session with the student to flesh out a course plan, across a multiple-semester horizon (depending on the student’s starting point). More specifically, when prompted with a student's area of study, interests/career paths, and prerequisite knowledge, the chatbot can "interview" the student to design potential assessments to test readiness for certain courses and plan future semesters' class selections (with respect to obtaining minors, for instance). The above task is best suited for chatbots that can engage in a personal level of conversation that another “pure optimization” model could not. 

LLM capabilities are an essential part of the final product. At their core, several features depend on the LLM having the capability to make tool calls, use data from scraped webpages, and validate the results. Any question that the student asks about information that can be found within the course roster, course review database, or Cornell’s program outline would require API calls to several endpoints. Additionally, since the LLM works alongside students as their “personal academic advisor” and provides in-depth detail on a variety of courses, general skills to summarize information retrieved from the above calls is also a capability that is required from our LLM. The LLM is able to not only answer scheduling questions but provide rationale behind every decision and explain to users why it believes it would be suited for them. If the student asks a question that is not part of the suite of capabilities, then the LLM provides a helpful message explaining that it does not know the answer, alongside a link to academic advising resources that could help answer the student’s question. That is, to prevent hallucinations, the information is cited from an approved source, and explicitly stated if not. 

The required agent retrieves evidence from the course roster, CU Reviews, and program requirements, filters options against student preferences, and plans a multi-semester schedule. It can ask clarifying questions, explain recommendations, and offer placement quizzes grounded in retrieved sequence evidence. The selected model is hosted Ollama Cloud `gemma4:31b`, called through the Ollama API over HTTPS. The app sends only task-relevant context, discloses hosted processing, validates model-proposed tool calls, and keeps deterministic planning checks authoritative.

The finished product plans multiple semesters of personalized course selections using current class rosters, course reviews, and major/minor requirements. It asks about student interests, offers evidence-grounded placement exams, and supports career-oriented course planning. It combines public-data APIs with hosted Gemma inference, citations, and deterministic checks so recommendations remain grounded in Cornell sources. The product focuses on undergraduate programs and can be adapted to other colleges with suitable public infrastructure. These features build on agentic modeling techniques for tool calls and chatbot interfaces.

## Requirements

- Python 3.12
- [`uv`](https://docs.astral.sh/uv/)
- An Ollama Cloud account and API key for live model-powered interactions. Automated tests and package builds do not require the key.

## Install

From the repository root, synchronize the locked runtime and development dependencies:

```powershell
uv sync --locked
```

## Configure hosted Ollama

Copy `.env.example` to `.env`, then replace the placeholder with your Ollama Cloud API key. `.env` is ignored by Git; do not commit or put the key in browser code.

```powershell
Copy-Item .env.example .env
```

On macOS, use this command in Terminal instead:

```sh
cp .env.example .env
```

The configured model is Ollama Cloud `gemma4:31b`; no local model download is needed. The app reads `OLLAMA_API_KEY` on the server. Each demo binds to `127.0.0.1:8765`, so run only one at a time.

## Run the app

Start the Class Roster demo:

```powershell
uv run --env-file .env python -m aidvisor.ui.class_roster_demo
```

Or start the Programs of Study demo:

```powershell
uv run --env-file .env python -m aidvisor.ui.programs_of_study_demo
```

Open the local address printed by the server. `--env-file .env` passes the configured key to the server process. Do not run both demos simultaneously; they use the same port.

## Run tests and coverage checks

The automated suite uses mocked model and source responses, so CI is deterministic, reproducible, and inexpensive; it does not need `OLLAMA_API_KEY` or make live model calls. Live-model checks are limited to separate, targeted manual runs because each call consumes the project's limited API budget and model output can vary. The automated suite does not establish live-model answer quality. Documented manual smoke tests check expected behavior, with their results recorded separately from automated metrics.

Install the matching Chromium build once before running the full suite or `uv run pytest tests/browser`:

```powershell
uv run playwright install chromium
```

```powershell
uv run pytest --hypothesis-seed=20261212 --cov=shared_contracts_and_public_data_foundations --cov=aidvisor.planning --cov=aidvisor.agent --cov-branch --cov-report=term --cov-report=json:.coverage-report.json
uv run python scripts/check_coverage.py .coverage-report.json
```

The coverage checker enforces the approved 80% line and 70% branch targets for Units 1–3. Unit 4 has no separate numeric coverage target. To build the package, run `uv build`.

## Project records

AI-DLC requirements, user stories, design artifacts, approved code-generation plans, code summaries, and build/test results are documented under [`aidlc-docs/`](aidlc-docs/). The build/test summary distinguishes automated results from checks manually reported.


### (Initial) Collaboration Plan [Retained From Milestone]

For the collaboration plan towards the mid-semester milestone, the professor has provided us with in-person meeting times during class periods on Tuesday, November 17th, Thursday, November 19th, and Tuesday, November 24th. If the in-class work sessions are not sufficient for completing this part of the project, we will meet on Zoom on Friday, November 20th, at 7pm. We will follow the standard of one member (Nikhil) running the AI-DLC and the group as a collective approving ideas. Regarding the final project, we will meet after every Tuesday class (weekly), in-person (over lunch) to discuss our project and work on completion of our final product. Should these meetings not be enough, we can also meet on Saturdays at 12pm (so a total of two meetings per week), though weekend meetings will be over Zoom. All communication between meetings will be done via an iMessage group chat, which we have set up. Work will be divided equally between members, since most of the project work will be done in joint sessions. That is, work (at least as measured in hours) will be equal. However, if work is done asynchronously, an individual team member will complete one part of the project, followed by the rest of the team members reading over it to ensure standards are met, and everyone is on the same page before continuing to work as a group. This asynchronous work will be partially dependent on weekly availability: if certain members have easier schedules than others during a particular week, they will be the ones completing parts of the project, while the others will be supplementing.

### Post-Collaboration Report

Throughout the implementation process, we followed the standard of one member (Nikhil) running the AI-DLC and the group as a collective approving ideas. Over multiple work sessions on Zoom, he ran the AI-DLC workflow, while sharing his screen for other members to comment and discuss approvals to push the project in the right direction. Hence, as specified before work was divided equally between members, since most of the project work was done in joint sessions. That is, work (at least as measured in hours) was equal. In total, we spent around 20 hours on this project.
