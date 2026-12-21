# 🤖 AI Data Analyst

Upload CSV, Excel, PDF, Parquet, XML, SQLite, ODS, Feather, TSV, or JSON data. Ask questions in plain English and get charts and insights.

[![Live Demo](https://img.shields.io/badge/demo-live-brightgreen)](https://askthedata-ai.streamlit.app/)
[![Streamlit](https://img.shields.io/badge/streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://askthedata-ai.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/ayush-s-tomar/ai-data-analyst/actions/workflows/ci.yml/badge.svg)](https://github.com/ayush-s-tomar/ai-data-analyst/actions/workflows/ci.yml)

[Project guide](docs/PROJECT_GUIDE.md) · [Technical article](docs/ai-generated-analysis-with-a-sandbox.md) · [Security model](SECURITY.md) · [Live demo](https://askthedata-ai.streamlit.app/)

## TL;DR

- 💬 Ask in plain English; the AI writes pandas/seaborn code, runs it, and explains the actual output.
- 🛡️ Generated code is validated and isolated in a separate, time-limited process; optional Docker mode adds stronger isolation.
- 📁 Analyze 10 file formats without conversion.
- 🧹 Review data quality, choose sheets or tables, convert numbers stored as text, and mask sensitive columns.
- 📏 Known-answer benchmark and 289 passing tests (2 skipped), run in CI on Linux and Windows.
- 🆓 Free to run with Groq's free tier and Streamlit Community Cloud.

## 📸 Demo

![AI Data Analyst demo — sales rep performance heatmap by region](assets/ai-data-analyst-demo.png)

Ask *"Show me the sales rep performance heatmap by region"* to generate a chart and explanation from your data.

![AI Data Analyst highlight reel](assets/ai-data-analyst-highlight.gif)

[Watch the full walkthrough](https://github.com/user-attachments/assets/8920ab9e-936d-456d-b58d-496543618e43).

## ✨ Features

| Feature | Description |
|---|---|
| 📁 Multi-format upload | CSV, Excel, PDF, Parquet, XML, SQLite, ODS, Feather, TSV, and JSON |
| 🗂️ Sheet and table selector | Choose which Excel sheet or SQLite table to analyze |
| 🧹 Data-quality summary | Identify missing values, duplicates, and numbers stored as text |
| 🙈 Column masking | Exclude sensitive columns from model requests |
| 💬 Natural language queries | Ask questions in plain English |
| 📊 Auto-generated charts | Create and download charts from AI-written pandas/seaborn code |
| 📝 Report download | Export the analysis as a report |
| ✅ Grounded explanations | Explanations use real output after code runs |
| 🔁 Self-repair | Give the model one chance to repair failed or empty analyses |
| 🙅 Honest refusals | Clearly say when the data cannot answer a question |
| 🧠 Session memory | Build follow-up questions on previous answers |
| 💡 Smart starters | Suggest questions based on the uploaded file |
| ⏱️ Rate-limit messages | Explain when the free quota is used and how long to wait |

## Tour of the app

| View | What you can do |
|---|---|
| Chat | Ask questions, view summaries and charts, inspect Approach / Code / Output, and pin answers |
| Data | Search and choose columns, clean rows with undo, and export CSV or Excel |
| Explore | Inspect columns, missing values, and correlations without a model call |
| Dashboard | Arrange pinned answers and charts and download a standalone HTML page |

## 🛡️ Security summary

- Generated code is statically checked against an import and attribute allow-list, then runs with restricted builtins in a separate process with a timeout and resource limits.
- Optional Docker mode runs each script in a no-network, read-only container.
- Column names, data types, summary statistics, and sample rows are sent to Groq; masked columns are excluded. Data is not stored between sessions.

> This is defence in depth, not a hardened sandbox. The default worker shares the app's OS user, and the public demo uses a shared API key. Don't upload sensitive data to the public demo. See the [full security model](SECURITY.md).

## 🚀 Setup

Get a free [Groq API key](https://console.groq.com), then install the app:

**Windows (PowerShell)**

```powershell
git clone https://github.com/ayush-s-tomar/ai-data-analyst.git
cd ai-data-analyst/streamlit_app
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**

```bash
git clone https://github.com/ayush-s-tomar/ai-data-analyst.git
cd ai-data-analyst/streamlit_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Add your key to `streamlit_app/.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "YOUR_GROQ_KEY"
```

Run `streamlit run streamlit_app.py` from `streamlit_app/`. See the [project guide](docs/PROJECT_GUIDE.md) for Docker and deployment instructions.

## 🧪 Tests

From the repository root:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m flake8 streamlit_app tests benchmark --count --statistics
```

The tests cover sandbox validation and isolation, file readers, column masking, reports, rate limits, and model orchestration using a fake client. They never call the Groq API. The real-container worker integration test is opt-in with `ADA_TEST_DOCKER=1`.

## 📏 Benchmark

Known-answer questions go through the real pipeline and are checked against pandas ground truth. Running a benchmark uses Groq API quota; details are in the [project guide](docs/PROJECT_GUIDE.md).

| Tier | Questions | Result |
|---|---|---|
| Basic (single-step aggregations, 3 refusals) | 30 | 30/30 |
| Hard (multi-step, messy data, near-miss refusals, 3 runs each) | 21 | 19/21 questions, 58/63 runs |

## ⚠️ Limitations

- **Not a full sandbox.** The default worker shares the host with the app. Docker mode is stronger but is not available on Streamlit Community Cloud.
- **No authentication or persistence.** The app is designed for one user; uploaded data and session memory last only for the browser session.
- **Model answers can be wrong.** Check important numbers and conclusions against your data.
- **Best for files up to 25 MB.** Larger workloads may be slow on the free Streamlit Cloud tier.

For app details, architecture, deployment, and contribution guidance, see the [project guide](docs/PROJECT_GUIDE.md).
