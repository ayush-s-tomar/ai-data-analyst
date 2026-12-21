# 🤖 AI Data Analyst

Upload your data — CSV, Excel, PDF, Parquet, XML, SQLite, ODS, Feather, TSV, or JSON. Ask questions in plain English. Get instant charts & insights.

[![Live Demo](https://img.shields.io/badge/demo-live-brightgreen)](https://askthedata-ai.streamlit.app/)
[![Streamlit](https://img.shields.io/badge/streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://askthedata-ai.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/ayush-s-tomar/ai-data-analyst/actions/workflows/ci.yml/badge.svg)](https://github.com/ayush-s-tomar/ai-data-analyst/actions/workflows/ci.yml)

**[Technical case study](https://github.com/ayush-s-tomar/ayush-s-tomar/blob/main/case-studies/askmydocs.md)** · **[Technical article](docs/ai-generated-analysis-with-a-sandbox.md)** · **[Live demo](https://askthedata-ai.streamlit.app/)** · **[Security model](SECURITY.md)**

## TL;DR

- 💬 **Ask in plain English.** The AI writes the pandas/seaborn code, the app runs it, and the explanation is written from the **actual output**, not guessed in advance.
- 🛡️ **Generated code is contained.** Every script is checked against an import/attribute allow-list and runs in a separate, time-limited process that does not inherit your API key. An optional Docker mode adds a network-less, read-only container (see [Security model](#-security-model)).
- 📁 **10 file formats, zero conversion step** — CSV, Excel, PDF, Parquet, XML, SQLite, ODS, Feather, TSV, JSON.
- 🧹 **Data-aware.** Pick the sheet or table to analyse, see a data-quality summary on upload, convert numbers stored as text, and mask sensitive columns before anything is sent to the model.
- 📏 **Measured.** A known-answer benchmark and 289 passing tests (2 skipped), run in CI on Linux and Windows (see [Benchmark](#-benchmark)).
- 🆓 **Free to run** — Groq's free tier for inference, Streamlit Community Cloud for hosting.
- 🔁 **Migrated for a real reason** — moved off FastAPI + React (Render + Vercel) after Render's free tier kept running out; now one Streamlit app and one deploy target (see [Why Streamlit](#-why-streamlit-over-fastapi--react)).

## 📚 Contents

[Demo](#-demo) · [Features](#-features) · [Tour of the app](#-tour-of-the-app) · [Supported Formats](#-supported-file-formats) · [How it works](#-how-it-works) · [Security model](#-security-model) · [Live Demo](#-live-demo) · [Tech Stack](#-tech-stack) · [Why Streamlit](#-why-streamlit-over-fastapi--react) · [Local Setup](#-local-setup) · [Tests](#-tests) · [Docker](#-docker) · [Deployment](#-deployment-streamlit-community-cloud) · [Project Structure](#-project-structure) · [Benchmark](#-benchmark) · [Limitations](#-limitations) · [Roadmap](#-roadmap) · [Contributing](#-contributing) · [License](#-license)

## 📸 Demo

![AI Data Analyst demo — sales rep performance heatmap by region](assets/ai-data-analyst-demo.png)

Asking *"Show me the sales rep performance heatmap by region"* generates a heatmap in seconds — no code required. The AI writes the pandas/seaborn code, the app runs it, and the explanation describes what the results mean.

![AI Data Analyst highlight reel](assets/ai-data-analyst-highlight.gif)

🎬 **Full walkthrough:**

https://github.com/user-attachments/assets/8920ab9e-936d-456d-b58d-496543618e43

## ✨ Features

| Feature | Description |
|---|---|
| 📁 Multi-format upload | Drag and drop CSV, Excel, PDF, Parquet, XML, SQLite, ODS, Feather, TSV or JSON — no setup, no conversion |
| 🗂️ Sheet and table selector | Choose which Excel sheet or SQLite table to analyse instead of silently getting the first one |
| 🧹 Data-quality summary | Missing values, duplicates and numbers stored as text are flagged on upload, with a one-click conversion |
| 🙈 Column masking | Hide sensitive columns so their values are not sent to the model |
| 💬 Natural language queries | Ask questions the way you'd ask a colleague |
| 📊 Auto-generated charts | Bar, line, scatter, heatmap, and more, from AI-written pandas/seaborn code, with PNG download |
| 📝 Report download | Export the analysis as a report |
| ✅ Grounded explanations | The explanation is generated after the code runs, from the real printed output |
| 🔁 Self-repair | If generated code fails, or runs but produces nothing, the model gets one chance to fix it |
| 🙅 Honest refusals | Asking about a column that doesn't exist returns a clear "can't answer", not an invented number |
| 🧠 Session memory | Follow-up questions build on previous answers |
| 💡 Smart starters | Suggested questions are built from your file's own columns |
| ⏱️ Clear rate-limit messages | Tells you when the free quota is used up and how long to wait |
| ⚡ Fast inference | Powered by Groq |
| 🆓 100% free to run | No paid API keys required |

## Tour of the app

| View | What you can do |
|---|---|
| Chat | Ask in plain English. Each answer has a summary, any chart, and Approach / Code / Output tabs. Follow-up ideas, regenerate, clear chat and pin to dashboard sit under it |
| Data | Search every column, choose columns, clean the data (duplicates, missing values, extra spaces) with undo, and export the rows as CSV or Excel |
| Explore | Column explorer, missing-value ranking and correlations in plain English. None of it calls the model |
| Dashboard | Pinned answers and charts side by side, downloadable as a standalone HTML page |

Errors are shown as short, friendly messages with a retry button, and a failed question does not use up your free quota.

Figures quoted in an explanation are checked against the printed output, and each answer lists the columns it used. An analysis can be saved as a small JSON file (the questions only, never any data) and replayed on another dataset.

## 📂 Supported File Formats

| Format | Extension |
|---|---|
| CSV | `.csv` |
| Excel | `.xlsx`, `.xls` |
| PDF | `.pdf` |
| Parquet | `.parquet` |
| XML | `.xml` |
| SQLite | `.db`, `.sqlite`, `.sqlite3` |
| OpenDocument Spreadsheet | `.ods` |
| Feather | `.feather` |
| TSV | `.tsv` |
| JSON | `.json` |

Files are limited to 25 MB. Pickle files are intentionally **not** supported, because unpickling an untrusted file can execute arbitrary code. PDF support targets text-based PDFs with tables; scanned PDFs are not supported.

## 🧭 How it works

1. **Upload** — the file is parsed into a pandas DataFrame (`file_readers.py`).
2. **Ask** — your question, a compact description of the data and recent chat history go to the model (`analyst.py`).
3. **Code** — the model returns pandas/seaborn code, or `CANNOT_ANSWER` if the data can't answer the question.
4. **Run** — the code is validated and executed in an isolated worker (`sandbox.py`).
5. **Repair** — on an error, the model gets one chance to fix its code.
6. **Explain** — a second model call explains the real output and charts.

## 🛡️ Security model

AI-generated code is the main risk of this kind of app, so it is contained in layers:

- **Static validation.** Only pandas, numpy, matplotlib, seaborn and a few standard-library modules can be imported. Dunder/private attribute access, `open`, `eval`, `exec`, `getattr`, file/network helpers (`read_*`, `to_csv`, `savefig`, `load`, …) and class definitions are rejected before anything runs.
- **Restricted builtins.** The code runs with a small allow-list of builtins and a guarded `import`.
- **Process isolation.** Code runs in a separate Python process with a scrubbed environment (the Groq key is not inherited), a 25-second wall-clock timeout, and CPU / file-size limits on Linux.
- **Optional Docker mode.** With `SANDBOX_MODE=docker` each script runs in a throwaway container: no network, read-only filesystem, 512 MB memory, 1 CPU, 64 processes, all capabilities dropped (see [Docker](#-docker)).
- **Tested.** The test suite includes attack-style regression cases (`import os`, `__class__` tricks, `pd.read_csv('/etc/passwd')`, file writes, infinite loops, output caps, environment leakage) plus checks that ordinary analysis code is not over-blocked.

> **This is defence in depth, not a hardened sandbox.** In the default subprocess mode the worker runs as the same OS user as the app, an allow-list can still leak, and the public demo uses a shared API key. Don't upload sensitive data to the public demo. Use Docker mode for stronger isolation; for multi-user production use, run the worker in a container or microVM.

**Privacy:** column names, data types, summary statistics and the first rows of your file are sent to Groq's API so the model can write code. Columns you mask are excluded. Nothing is stored between sessions. Cell values can contain text that tries to steer the model (prompt injection), which is another reason the code sandbox matters.

See [`SECURITY.md`](SECURITY.md) for the full threat model and how to report a vulnerability.

## 🌐 Live Demo

**[askthedata-ai.streamlit.app](https://askthedata-ai.streamlit.app/)** — single-service Streamlit app, no separate backend to wake up. Streamlit Community Cloud puts apps without traffic to sleep (after about 12 hours), so the first visit after a quiet period may show a "wake this app up" button and take a few seconds to start.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| App | Streamlit |
| AI Model | Groq API — `openai/gpt-oss-120b` |
| Data Processing | pandas, numpy, matplotlib, seaborn |
| Code isolation | Python `ast` validation + subprocess (optional Docker) |
| Testing / CI | pytest, flake8, GitHub Actions (Linux and Windows), bandit, pip-audit, Dependabot |
| Hosting | Streamlit Community Cloud |

## 🔄 Why Streamlit over FastAPI + React?

This project originally shipped as a FastAPI backend + React frontend, deployed on Render + Vercel. That setup meant two services to keep alive, a keep-alive ping workaround for Render's free-tier cold starts, and CORS/deployment coordination across two platforms for a single-user data tool that didn't need it. Render's free tier also spins services down after 15 minutes of inactivity and shares one 750-hour monthly allowance across a workspace, which the setup kept exhausting.

Streamlit collapses that into one Streamlit app and one deployment target, so there is at most one cold start (Streamlit Cloud's own). A better fit for the actual use case. The legacy code is kept for reference but is no longer the deployed path. Moving back to a container host only makes sense if the app needs always-on hosting, per-user accounts or stronger isolation than a subprocess — see the [Roadmap](#-roadmap).

## 🚀 Local Setup

### Prerequisites

Get a free Groq API key — no credit card needed:

1. Sign up at [console.groq.com](https://console.groq.com)
2. Go to **API Keys** → **Create API Key**

### Run it

**Windows (PowerShell)**

```powershell
git clone https://github.com/ayush-s-tomar/ai-data-analyst.git
cd ai-data-analyst/streamlit_app
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**

```bash
git clone https://github.com/ayush-s-tomar/ai-data-analyst.git
cd ai-data-analyst/streamlit_app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` inside `streamlit_app/` (this file is gitignored):

```toml
GROQ_API_KEY = "YOUR_GROQ_KEY"
```

Start the app:

```bash
streamlit run streamlit_app.py
```

✅ App running at `http://localhost:8501`

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m flake8 streamlit_app tests benchmark --count --statistics
```

The suite (289 passed, 2 skipped) covers the code sandbox (blocked imports, attribute tricks, escape-route regressions, timeouts, output caps, key isolation), all file readers, column masking, report building, rate-limit messages, and the model orchestration with a fake client (explanations grounded in real output, refusals, repair, history cap). Tests never call the Groq API. One integration test that runs the worker inside a real container is opt-in (`ADA_TEST_DOCKER=1`).

CI runs lint and tests on Linux and Windows on every push and pull request. A separate workflow runs `bandit` and `pip-audit` weekly, and Dependabot proposes dependency updates.

## 🐳 Docker

### Run the app in a container

```bash
docker build -t ai-data-analyst .
docker run --rm -p 8501:8501 -e GROQ_API_KEY=YOUR_GROQ_KEY ai-data-analyst
```

The container runs as a non-root user and the key is passed as an environment variable, never baked into the image. Running the app in a container does not by itself isolate the generated-code worker from the app.

### Stronger isolation: Docker sandbox mode

Build the image, then run the app with `SANDBOX_MODE=docker` so every generated script runs in a throwaway container (no network, read-only filesystem, 512 MB memory, 1 CPU, 64 processes, all capabilities dropped):

**macOS / Linux**

```bash
docker build -t ai-data-analyst .
SANDBOX_MODE=docker streamlit run streamlit_app/streamlit_app.py
```

**Windows (PowerShell)**

```powershell
docker build -t ai-data-analyst .
$env:SANDBOX_MODE = "docker"
streamlit run streamlit_app/streamlit_app.py
```

The public Streamlit Cloud demo cannot run Docker, so it uses the default `subprocess` mode.

## ☁️ Deployment (Streamlit Community Cloud)

1. Push your project to GitHub
2. Streamlit Cloud → New app → connect your repo
3. Set entry point to `streamlit_app/streamlit_app.py`
4. Add secret: `GROQ_API_KEY = your key`
5. Deploy

## 📂 Project Structure

```
ai-data-analyst/
├── streamlit_app/
│   ├── analysis_file.py
│   ├── analyst.py
│   ├── cache.py
│   ├── cleaning.py
│   ├── cleaning_view.py
│   ├── dashboard.py
│   ├── dashboard_view.py
│   ├── errors.py
│   ├── explore.py
│   ├── explorer_view.py
│   ├── export.py
│   ├── file_readers.py
│   ├── followups.py
│   ├── landing.py
│   ├── limits.py
│   ├── provenance.py
│   ├── replay_view.py
│   ├── report.py
│   ├── sample_data.py
│   ├── sandbox.py
│   ├── scriptexport.py
│   ├── streamlit_app.py
│   ├── telemetry.py
│   ├── ui_helpers.py
│   ├── verify.py
│   ├── version.py
│   ├── workspace.py
│   ├── requirements.txt
│   └── .streamlit/           # config.toml (secrets.toml is gitignored)
├── docs/
│   ├── ai-generated-analysis-with-a-sandbox.md
│   ├── ARCHITECTURE.md
│   └── PRODUCTION_DEPLOYMENT.md
├── scripts/
│   └── check.ps1
├── tests/                    # pytest suite
├── benchmark/                # Known-answer accuracy benchmark (basic and hard tiers)
├── legacy/
│   ├── backend/              # Archived FastAPI backend (not deployed)
│   └── frontend/             # Archived React frontend (not deployed)
├── assets/                   # Demo images and screenshots
├── .github/                  # CI, security workflow, Dependabot, PR template
├── Dockerfile
├── SECURITY.md
└── CONTRIBUTING.md
```

> `backend/` and `frontend/` are archived under `legacy/` for reference only — see [`legacy/README.md`](legacy/README.md) for why they were retired. They are not maintained and not part of the active deployment.

## 💡 Example Prompts

Try asking things like:

- "Show me a bar chart of sales by region"
- "What's the revenue trend over time?"
- "Which product performs best by units sold?"
- "Compare customer ratings across segments"
- "Show me the sales rep performance heatmap by region"

## 📏 Benchmark

Known-answer questions are run through the real pipeline (prompt, generated code, sandbox, output) and checked against pandas ground truth. Run it with `python -m benchmark.run_benchmark` (basic) or `python -m benchmark.run_hard` (hard). These calls use your Groq API quota.

| Tier | Questions | Result |
|---|---|---|
| Basic (single-step aggregations, 3 refusals) | 30 | 30/30 |
| Hard (multi-step, messy data, near-miss refusals, 3 runs each) | 21 | 19/21 questions, 58/63 runs |

How the hard tier was developed: the first run scored 16/21 with a last-line checker. Reviewing the failures showed three checker artifacts and two ambiguous questions, so the checker and questions were changed after seeing results. The one real model weakness found was inconsistent refusal when a question's premise is missing from the data (for example "last year vs this year" on a single year). A prompt rule was added for it. Validation of that rule is pending, so treat 19/21 as an upper bound. Datasets are synthetic and each run uses one model (`openai/gpt-oss-120b`).

## Documentation

- [Architecture and threat model](docs/ARCHITECTURE.md)
- [Production deployment runbook](docs/PRODUCTION_DEPLOYMENT.md)
- [Technical article draft: generated analysis with a sandbox](docs/ai-generated-analysis-with-a-sandbox.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Contributing](CONTRIBUTING.md)

## Feedback and community

- [Report a reproducible bug](https://github.com/ayush-s-tomar/ai-data-analyst/issues/new?template=bug_report.yml)
- [Request a focused feature](https://github.com/ayush-s-tomar/ai-data-analyst/issues/new?template=feature_request.yml)
- [Share live-demo feedback](https://github.com/ayush-s-tomar/ai-data-analyst/issues/new?template=demo_feedback.yml)
- [Browse Discussions](https://github.com/ayush-s-tomar/ai-data-analyst/discussions) for setup questions and ideas when enabled

Please use synthetic or redacted examples in public reports. Never include uploaded data, API keys, or private prompts.

## ⚠️ Limitations

- **The default containment is not a full sandbox.** Generated code is validated and runs in a separate time-limited process, but that process shares the host with the app. Docker mode is stronger but cannot run on Streamlit Community Cloud. The public demo uses a shared Groq API key, so treat it as a personal analysis tool and don't upload sensitive data.
- **No authentication.** Single-user by design; there's no login and no per-user isolation.
- **No persistence.** Uploaded data and session memory live only for the current browser session.
- **Model answers can still be wrong.** Explanations are grounded in the code's real output, but the model chooses the analysis. Check important numbers against your data, and be cautious about conclusions from very small samples.
- Best suited for exploratory analysis on datasets that fit comfortably in memory (25 MB upload limit); very large files may be slow on the free Streamlit Cloud tier.

## 🗺️ Roadmap

- [x] Allow-list validation and subprocess isolation with a time limit for AI-generated code
- [x] Downloadable chart exports (PNG)
- [x] Accuracy benchmark on known-answer datasets
- [x] Optional Docker sandbox mode (local)
- [x] Sheet/table selector, column masking and report download
- [ ] Hosted container or microVM isolation for multi-user deployments
- [ ] Validate the refusal rule on fresh benchmark questions
- [ ] Multi-file sessions (join or compare across two uploads)
- [ ] Saved query history across sessions
- [ ] Basic auth for a shareable multi-user deployment

## 🤝 Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Run `python -m pytest -q` and `python -m flake8 streamlit_app tests benchmark` before opening a pull request. Anything that touches the sandbox needs an attack-style regression test.

## 📄 License

MIT — free to use, modify, and deploy.

## 👤 Author

**Ayush Singh Tomar** — [GitHub](https://github.com/ayush-s-tomar) · [LinkedIn](https://linkedin.com/in/ayushsinghtomar) · [Portfolio](https://ayush-s-tomar.vercel.app)
