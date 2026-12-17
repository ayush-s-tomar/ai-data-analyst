# Changelog

## Unreleased
- Figure check: quoted numbers are compared with the printed output, and each answer lists the columns it used
- Save an analysis as a small JSON file (questions only) and replay it on another dataset
- Headless UI tests (Streamlit AppTest) with a fake AI client, and a coverage floor in CI

## 1.3.0 (UI polish)
- Friendly error messages with a retry button; failed questions no longer use up the free quota
- Honest loading steps, mobile spacing, wrapping buttons, focus outlines and chart captions
- Tour of the app in the README
- Data view with search and column picker; column explorer, missing-value and correlation views
- Export the shown rows as CSV or Excel
- Cleaning actions (duplicates, missing values, trim spaces) with undo and restore
- Pin answers to a session dashboard and download it as a standalone HTML page
- UI: light theme, landing screen with three-step explainer and sample-data button
- UI: dataset header card, sidebar panels (columns, data health, export, memory)
- UI: app split into landing and workspace modules, complexity exemption removed

## 1.2.0 and earlier
- Built-in sample dataset button, numeric column profile, per-session answer cache
- Question cleaning and length cap, privacy-safe timing logs
- Version shown in the sidebar and `scripts/check.ps1`
- Zip-bomb guard for xlsx/ods and a 60-page cap for PDFs
- Prompt-injection hardening: dataset text declared untrusted, line breaks flattened in cells
- Detection and conversion of text numbers with commas and currency symbols
- Download generated code as a runnable script
- Benchmark runner: `--only` filter, separate partial-results file, no overwrite on API errors
- CI matrix: Python 3.12 and 3.13 on Linux and Windows
- Sheet and table selector for Excel, ODS and SQLite
- Sensitive column masking in prompts
- Data-quality check and one-click text-to-number conversion
- Bring-your-own Groq key and per-session cap for the shared key
- Markdown report download
- Robust CSV/TSV decoding and delimiter detection; defusedxml for XML
- `SANDBOX_MODE=docker` isolation, Dockerfile
- Repair attempt when generated code prints nothing
- Clearer rate-limit and daily-quota messages
- Benchmarks: 30-question basic tier and 21-question hard tier
- CI on Linux and Windows with coverage; scheduled security workflow

## 1.1.0 (sandbox hardening)
- Blocked frame, generator, code and traceback introspection
- Removed `string` from allowed imports
- Blocked additional file-writing helpers; added address-space limit on Linux
