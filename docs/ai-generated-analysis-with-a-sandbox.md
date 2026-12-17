---
title: "What Happens When an AI Writes the Data Analysis Code?"
published: false
description: "Lessons from building a grounded natural-language data analyst with an executable-code sandbox, known-answer benchmarks, and explicit security limits."
tags: ai, python, dataanalytics, security
---

# What Happens When an AI Writes the Data Analysis Code?

A natural-language data analyst is easy to demo: upload a CSV, ask a question, and show a chart. The difficult part starts when the answer is produced by code that a model wrote at runtime.

This article explains how [AI Data Analyst](https://github.com/ayush-s-tomar/ai-data-analyst) approaches that problem. The project accepts common tabular and document formats, asks a model to write pandas/seaborn code, executes that code in a constrained worker, and generates the explanation only after inspecting the real output.

The important design choice is that the project treats generated code as untrusted input. It also treats benchmark scores as evidence with limits, rather than as a claim that the model is always right.

## The product problem is not “make a chart”

The happy path is straightforward:

1. Read a file into a DataFrame.
2. Describe the available columns to the model.
3. Ask the model for analysis code.
4. Execute the code.
5. Explain the result.

Each step can fail. A parser can choose the wrong sheet. A model can invent a column, answer a question the data cannot support, or generate code that reads a file. A chart can be technically valid while the accompanying prose quotes a number that never appeared in the output.

The project therefore has three separate correctness goals:

- **Data correctness:** the answer should be computed from the uploaded dataset.
- **Execution safety:** generated code should not freely access the host.
- **Explanation grounding:** the prose should describe observed output, not an imagined result.

They are related, but none of them implies the others.

## Architecture: generate, validate, execute, explain

The active path is a single Streamlit application. The model receives a compact dataset description, the user’s question, and recent conversation history. It returns either a refusal (`CANNOT_ANSWER`) or a small Python program intended for pandas and plotting libraries.

Before execution, the program is parsed with Python’s `ast` module. Imports, attributes, builtins, and known file/network helpers are checked against an allow-list. Dunder and private access, `open`, `eval`, `exec`, dynamic imports, file readers, and write helpers are rejected. This is a policy filter, not a proof that Python has become safe.

Accepted code runs in a separate worker process with a scrubbed environment. The worker does not inherit the Groq API key. It has a wall-clock timeout, output and chart-size caps, and Linux resource limits for CPU, memory, and file size. The original DataFrame is copied before execution so an analysis cannot mutate the caller’s state.

Only after execution does the application ask the model to explain the answer. The explanation receives the printed output and chart context. The UI also exposes Approach, Code, and Output tabs so a visitor can inspect what happened rather than trusting a single paragraph.

For local deployments, `SANDBOX_MODE=docker` adds a stronger boundary around each generated script: no network, read-only filesystem, a temporary filesystem, a memory limit, one CPU, a process limit, dropped capabilities, and `no-new-privileges`. The public Streamlit demo cannot launch sibling containers, so it uses the default subprocess mode.

## Why the benchmark is deliberately small

The repository contains a known-answer benchmark rather than a collection of subjective screenshots. Each question runs through the real prompt → generated code → sandbox → output pipeline and is checked against pandas ground truth.

The current results are:

| Tier | Scope | Result |
| --- | --- | --- |
| Basic | 30 aggregations and refusals | 30/30 |
| Hard | 21 multi-step, messy-data, and near-miss questions; 3 runs each | 19/21 questions, 58/63 runs |

The hard tier is more useful than the basic tier, but it is not a universal accuracy score. The datasets are synthetic, one model is used, and some questions involve judgment about whether a refusal is appropriate. The checker was revised after reviewing early failures, so the result should be read as a measured snapshot and an upper bound, not a guarantee.

That discipline matters. A benchmark that changes its questions after seeing failures can become a product-development tool, but it should not be presented as an untouched academic evaluation.

## Failure cases that shaped the design

The most valuable failures were not dramatic jailbreaks. They were ordinary cases where a plausible answer would have been misleading:

- A question asked for a comparison across years when the dataset contained only one year. The correct behavior was to refuse rather than manufacture a comparison.
- Generated code referred to a near-miss column name. The repair loop could fix some cases, but it was bounded to one attempt so repeated model calls could not become an uncontrolled loop.
- A checker initially treated a formatting artifact as a model failure. Inspecting the failure led to a better checker, not a bigger claim about model quality.
- A generated chart looked correct while its prose contained a number that was not printed by the program. Explanations are now generated after execution, and figures are checked against output where possible.

These cases suggest a practical rule: evaluate the whole system, including refusal behavior, repair behavior, parsing, checking, and the user interface—not only the model’s first response.

## The sandbox threat model

The sandbox is designed against accidental or model-generated misuse such as importing `os`, reading `/etc/passwd`, writing files, leaking environment variables, using dunder traversal, or consuming CPU indefinitely. The test suite contains attack-style regression cases for those routes as well as ordinary analysis code that must remain allowed.

It is not a hardened production sandbox. In default subprocess mode the worker shares the host kernel and OS user with the app. A Python allow-list can have bypasses. Streamlit Community Cloud does not provide the sibling-container setup required for the stronger Docker mode. There is no authentication or per-user isolation, and the public demo uses a shared inference key.

This is why the README says not to upload sensitive data to the public demo. For a multi-user deployment, the next boundary should be a separately managed worker service in a container or microVM with explicit quotas, authentication, queueing, and monitoring. A documentation claim cannot substitute for that boundary.

## Operational lessons

A deployer should make the strongest available mode the normal mode for their environment, not leave it as an obscure flag. At minimum:

- Run the app as a non-root user.
- Prefer Docker sandbox mode for untrusted or multi-user workloads.
- Set ingress limits and a maximum upload size at the proxy as well as in the app.
- Keep the worker timeout, memory, process, output, and chart caps visible in configuration and runbooks.
- Do not log uploaded rows, prompts containing sensitive data, API keys, or generated code by default.
- Add health checks, restart policy, resource limits, and alerts before calling the deployment production-ready.
- Treat `bandit` and `pip-audit` findings as release blockers unless a documented, reviewed exception exists.

The project’s telemetry currently records privacy-safe timing and outcome counters rather than the dataset contents. That is enough to answer “is the app slow or failing?” but not enough for complete multi-tenant observability. A real service would add request identifiers, queue depth, worker exit reasons, and bounded metrics with retention controls.

## What I would build next

The next production step is not more prompt polish. It is a worker boundary that can be upgraded independently from the Streamlit UI. The worker would receive a validated analysis job, run in a container or microVM with a per-job identity and quotas, return bounded artifacts, and be destroyed or recycled after completion.

That separation would make it easier to add authentication, concurrency controls, rate limits, structured metrics, and an audit trail without pretending that a same-host subprocess is a security boundary.

## Closing thought

The useful lesson from this project is not that an LLM can write pandas code. It is that a credible AI data tool has to show its work, measure its weak spots, and state its security boundary precisely.

The live demo is available at [askthedata-ai.streamlit.app](https://askthedata-ai.streamlit.app/). The source, tests, benchmark, and security policy are in the [GitHub repository](https://github.com/ayush-s-tomar/ai-data-analyst). If you find a failure, please report it with a small reproducible example and never include private data in a public issue.
