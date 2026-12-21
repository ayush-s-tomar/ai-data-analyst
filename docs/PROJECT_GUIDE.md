# Project Guide

This guide collects app details and operational instructions that are not part of the README quick overview.

## Tour of the app

| View | What you can do |
|---|---|
| Chat | Ask in plain English. Each answer has a summary, any chart, and Approach / Code / Output tabs. Follow-up ideas, regenerate, clear chat and pin to dashboard sit under it. |
| Data | Search every column, choose columns, clean the data (duplicates, missing values, extra spaces) with undo, and export rows as CSV or Excel. |
| Explore | Inspect columns, rank missing values, and explore correlations in plain English. These tools do not call the model. |
| Dashboard | View pinned answers and charts side by side, and download them as a standalone HTML page. |

Errors are shown as short messages with a retry button, and a failed question does not use up the free quota. Figures quoted in an explanation are checked against printed output, and each answer lists the columns it used. An analysis can be saved as a small JSON file containing questions only, then replayed on another dataset.

## Supported file formats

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

Uploads are limited to 25 MB. Pickle files are not supported because unpickling untrusted files can execute code. PDF support targets text-based PDFs with tables; scanned PDFs are not supported.

## How it works

1. **Upload** — `file_readers.py` parses a file into a pandas DataFrame.
2. **Ask** — the question, a compact data description, and recent chat history go to the model through `analyst.py`.
3. **Generate** — the model returns pandas/seaborn code, or `CANNOT_ANSWER` if the data cannot answer the question.
4. **Run** — `sandbox.py` validates and executes the code in an isolated worker.
5. **Repair** — after an error, the model gets one chance to fix its code.
6. **Explain** — a second model call explains the real output and charts.

## Live demo

[askthedata-ai.streamlit.app](https://askthedata-ai.streamlit.app/) is a single-service Streamlit app. Streamlit Community Cloud may put apps without traffic to sleep; the first visit after a quiet period may require waking the app.

## Technology

| Layer | Technology |
|---|---|
| App | Streamlit |
| AI model | Groq API — `openai/gpt-oss-120b` |
| Data processing | pandas, numpy, matplotlib, seaborn |
| Code isolation | Python `ast` validation + subprocess (optional Docker) |
| Testing / CI | pytest, flake8, GitHub Actions (Linux and Windows), bandit, pip-audit, Dependabot |
| Hosting | Streamlit Community Cloud |

## Why Streamlit?

The project started as a FastAPI backend and React frontend on Render and Vercel. That meant two services, keep-alive workarounds for cold starts, and coordinating CORS and deployment across platforms for a single-user data tool. Render's free tier also spins services down after inactivity and shares a monthly allowance across a workspace. Streamlit consolidates the app and deployment into one service. A container host may be a better fit if always-on hosting, per-user accounts, or stronger isolation than a subprocess becomes necessary; see the [roadmap](#roadmap).

## Docker

Build and run the app container:

```bash
docker build -t ai-data-analyst .
docker run --rm -p 8501:8501 -e GROQ_API_KEY=YOUR_GROQ_KEY ai-data-analyst
```

The container runs as a non-root user. Passing the key as an environment variable keeps it out of the image. Running the app in a container does not by itself isolate the generated-code worker from the app.

For stronger local worker isolation, set `SANDBOX_MODE=docker`. Each generated script runs in a throwaway container with no network, a read-only filesystem, 512 MB memory, 1 CPU, 64 processes, and all capabilities dropped. For example:

```bash
docker build -t ai-data-analyst .
SANDBOX_MODE=docker streamlit run streamlit_app/streamlit_app.py
```

The public Streamlit Cloud demo cannot run Docker and uses the default subprocess mode.

## Deployment

1. Push the project to GitHub.
2. In Streamlit Community Cloud, create an app connected to the repository.
3. Set the entry point to `streamlit_app/streamlit_app.py`.
4. Add `GROQ_API_KEY` as an app secret.
5. Deploy.

## Project structure

```text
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
│   └── requirements.txt
├── docs/
├── scripts/
├── tests/
├── benchmark/
├── assets/
├── .github/
├── Dockerfile
└── SECURITY.md
```

## Example prompts

- "Show me a bar chart of sales by region"
- "What's the revenue trend over time?"
- "Which product performs best by units sold?"
- "Compare customer ratings across segments"
- "Show me the sales rep performance heatmap by region"

## Benchmark notes

Known-answer questions go through the real pipeline (prompt, generated code, sandbox, output) and are checked against pandas ground truth. Run `python -m benchmark.run_benchmark` for the basic tier or `python -m benchmark.run_hard` for the hard tier; both use Groq API quota.

The hard tier was developed through iterative question and checker changes after reviewing failures. It found inconsistent refusal when a question's premise is missing from the data (for example, comparing years when only one year is present). A prompt rule was added, but fresh validation is pending, so treat the reported score as an upper bound. Datasets are synthetic, and each run uses one model (`openai/gpt-oss-120b`).

## More information

- [Architecture and threat model](ARCHITECTURE.md)
- [Production deployment runbook](PRODUCTION_DEPLOYMENT.md)
- [Technical article: generated analysis with a sandbox](ai-generated-analysis-with-a-sandbox.md)
- [Security policy](../SECURITY.md)
- [Changelog](../CHANGELOG.md)
- [Contributing](../CONTRIBUTING.md)
