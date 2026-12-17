# Contributing

## Setup
```
git clone https://github.com/ayush-s-tomar/ai-data-analyst.git
cd ai-data-analyst
python -m venv venv
venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Before opening a pull request
```
python -m pytest -q
python -m flake8 streamlit_app tests benchmark --count --statistics
```
Both must pass. CI runs them on Linux and Windows.

For deployment or sandbox changes, read [`docs/PRODUCTION_DEPLOYMENT.md`](docs/PRODUCTION_DEPLOYMENT.md) and
[`SECURITY.md`](SECURITY.md) first. The default subprocess mode is defense in depth, not a hardened production sandbox.

## Guidelines
- One logical change per commit, with a message such as `feat:`, `fix:`, `test:`, `docs:` or `ci:`
- New behaviour needs a test. Anything that touches the sandbox needs an attack-style regression test
- Tests must not call the Groq API. Use the fake client pattern in `tests/test_analyst.py`
- Never commit `secrets.toml`, API keys or uploaded data
- Use the structured issue templates for bugs, features and demo feedback. Public reports must use synthetic or redacted data.

## Benchmarks
`python -m benchmark.run_benchmark` and `python -m benchmark.run_hard` call the real model and use your API quota.
If you change the prompt, run both and include the numbers in the pull request.

## UI tests
The Streamlit app is tested headlessly with Streamlit's `AppTest`. `tests/ui_kit.py` provides a fake Groq client and a fake
sandbox, so these tests never call the API or spend tokens. Add a test in `tests/test_ui_workspace.py` for any new button or view:

```
python -m pytest tests/test_ui_workspace.py -q
```

Security-sensitive changes should include an attack-style regression test and should not weaken the Docker-mode limits
without an explicit threat-model update. Run `bandit -r streamlit_app -ll` and `pip-audit -r streamlit_app/requirements.txt`
when changing runtime or dependency code; actionable findings should block a release unless a documented exception exists.
