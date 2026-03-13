# Deep Research

> **Agentic AI Research Suite** — a modular research system built on OpenAI Agents. It automatically plans web searches, summarizes findings, generates a detailed report, and emails the result.

---

## 🚀 What is this project?

`deep-research` is an **agent orchestration platform** that turns a single user query into a full research workflow:

1. **Plan** the best web searches to answer the query.
2. **Execute** those searches and summarize the results.
3. **Synthesize** a long-form, structured report in Markdown.
4. **Deliver** the report by email.

It is designed to be **serverless-friendly**, **extensible**, and **transparent**, with most behavior driven by simple instruction templates.

---

## 🧠 Core Technology Stack

### 🧩 Agent Framework (Agentic AI)
- **`openai-agents`** orchestrates the agent interactions.
- Agents are configured as:
  - **Planner Agent**: generates search terms
  - **Search Agent**: performs web searches and summarizes results
  - **Writer Agent**: composes the final report (Markdown)
  - **Email Agent**: sends the report as HTML via SendGrid

### 🛠 Infrastructure
- **Python 3.12+**
- **Pydantic v2 + pydantic-settings** for config parsing and validation
- **Gradio** for a lightweight local web UI (`deep_research/app.py`)
- **SendGrid** for email delivery
- **uv** CLI support (recommended) for running the app like a service

### ✅ Key Libraries
- `openai>=2.26.0` (OpenAI API client)
- `openai-agents==0.11.1` (agent orchestration)
- `pydantic-settings==2.13.1` (settings + `.env` support)
- `gradio==6.9.0` (UI)
- `sendgrid==6.12.5` (email)

---

## 🧬 Architecture Overview

### 1) Input → Planning
- `deep_research/app.py` collects a user query via the Gradio UI.
- `ResearchManager` passes the query to the **Planner Agent**, which constructs the web search plan.

### 2) Web Search → Summarization
- The **Search Agent** performs each planned search via `openai-agents` built-in web tool.
- Each search result is summarized in a short (2–3 paragraph, <300 words) format.

### 3) Report Assembly
- The **Writer Agent** transforms the query + summaries into a multi-page Markdown report.
- Output is validated through `ReportData` (Pydantic model).

### 4) Delivery
- The **Email Agent** uses a SendGrid tool (defined in `deep_research/tools/tools.py`) to send the report as an HTML email.

### 5) Traceability
- Each run emits an OpenAI trace ID (via `agents.trace`) to allow inspection in the OpenAI dashboard.

---

## 🔁 Code flow (what runs when)

1. **App startup** (`deep_research/app.py`)
   - Loads config via `DeepResearchSettings` (reads `deep_research/.env`).
   - Sets `OPENAI_API_KEY` in `os.environ`.
   - Instantiates `ResearchManager`.
   - Starts the Gradio UI and binds `run(query)` for user input.

2. **Query submission**
   - Gradio calls `run(query)`, which calls `ResearchManager.run(query)`.
   - `run()` generates progress updates and yields them to the UI.

3. **Search planning** (Planner Agent)
   - `ResearchManager._plan_searches()` calls `Runner.run(planner_agent, ...)`.
   - Planner Agent is built in `deep_research/_agents/agent_initializer.py`.
   - Output is validated into `WebSearchPlan` (Pydantic model).

4. **Web search + summarization** (Search Agent)
   - `ResearchManager._perform_searches()` calls `Runner.run(search_agent, ...)` for each term.
   - Agent uses `WebSearchTool` (from `openai-agents`) to fetch and summarize.

5. **Report generation** (Writer Agent)
   - `ResearchManager._write_report()` sends query + summaries to `writer_agent`.
   - Writer Agent produces Markdown report validated by `ReportData`.

6. **Email delivery** (Email Agent)
   - `ResearchManager._send_email()` sends the report to `email_agent`.
   - `email_agent` uses the SendGrid tool defined in `deep_research/tools/tools.py`.

7. **Completion**
   - The final markdown report is yielded back to the UI and displayed.

---

## ✅ Quickstart (Run locally)

### 1) Clone & install dependencies

```bash
git clone <repo-url>
cd deep-research
python -m venv .venv
.venv\Scripts\activate  # Windows
python -m pip install -U pip setuptools wheel
python -m pip install -e .
```

### 2) Configure credentials

Copy the example `.env` into the location the app expects:

```bash
copy .env.example deep_research\.env
```

Then edit `deep_research/.env` with your values:

- `OPENAI_API_KEY` (must start with `sk-`)
- `SENDGRID_API_KEY` (must start with `SG.`)
- `deep_research_from_email` (verified SendGrid sender)
- `deep_research_to_email` (recipient)

> ✅ `deep_research/.env` is ignored by Git (see `.gitignore`).

### 3) Run the app

You can run the app either via Python or the `uv` CLI (recommended):

```bash
# Recommended (uv auto-reloads and handles lifecycle)
uv run -m deep_research.app

# Direct Python run
python -m deep_research.app
```

Then open the local Gradio UI in your browser, type a query, and press **Run**.

---

## 🔧 Configuration & Customization

### Change the LLM model

The default model is `gpt-5.2`. Change it via `.env`:

```ini
model=gpt-4o
```

### Change the number of planned searches

The planner agent outputs a fixed number of searches controlled by:

```ini
deep_research_count=3
```

### Add or swap agents

Agent behavior is driven by simple instruction templates in `deep_research/_agents/`.
To customize behavior, edit the instruction strings or add new agent definitions in `deep_research/_agents/` and wire them through `AgentInitializer`.

---

## 🧠 Key Files & Responsibilities

- `deep_research/app.py` — UI + entrypoint + logging hookup
- `deep_research/research_manager.py` — orchestrates agent pipeline and yields status updates
- `deep_research/parameters.py` — config/validation and Pydantic models
- `deep_research/_agents/` — agent instructions (planner, search, writer, email)
- `deep_research/client/` — wrappers for OpenAI and SendGrid clients
- `deep_research/tools/tools.py` — tools exposed to agents (SendGrid email tool)
- `deep_research/logger.py` — logging configuration

---

## ✅ Health Check / Validation

- Settings load via `pydantic-settings` from `deep_research/.env`.
- Logging is configured by `deep_research/logger.py` and enabled in `deep_research/app.py`.
- `.env` is excluded from Git (safeguards secrets) and `.env.example` is provided.
- Agent outputs are validated via Pydantic models (`WebSearchPlan`, `ReportData`).

---

## 🧪 Suggested Improvements (Optional)

- Add unit/integration tests for the full agent pipeline.
- Add a `--dry-run` / `--no-email` mode to avoid actual email sending.
- Persist reports to disk or push to a database/Notion.
- Add a “verbose traces” mode that prints raw agent responses and prompt inputs.

---

Happy researching! 🧠✨
