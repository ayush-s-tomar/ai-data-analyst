# Production deployment runbook

AI Data Analyst is suitable for exploratory deployments and local containerized use. The default subprocess mode is defense in depth, not a hardened sandbox. Do not place sensitive or hostile multi-tenant workloads on the public demo or on a same-host subprocess deployment.

## Recommended baseline

For a private or multi-user deployment, run the Streamlit app as a non-root user behind an authenticated reverse proxy and set `SANDBOX_MODE=docker`. Keep the generated-code worker in a separately managed container boundary where possible. A microVM or dedicated worker service is the stronger next step when the threat model includes mutually untrusted tenants.

The application already applies a 25 MB upload limit, a 25-second execution timeout, bounded output and chart sizes, and Linux CPU, memory, and file-size limits in subprocess mode. Docker mode additionally uses no network, a read-only root filesystem, a temporary filesystem, 512 MB memory, one CPU, 64 processes, dropped capabilities, and `no-new-privileges`. Treat these as starting points, not capacity planning.

## Container checklist

- Build from the repository `Dockerfile` and verify the image runs as the non-root `app` user.
- Pass `GROQ_API_KEY` at runtime through the platform secret store; never bake it into an image or commit it.
- Set `SANDBOX_MODE=docker` for local or self-hosted deployments that can launch worker containers.
- Apply a restart policy, CPU/memory limits for the app container, and an ingress request-body limit no larger than the application’s file cap.
- Restrict outbound network access for the app where the deployment permits it, except for the required model API endpoint.
- Do not mount the host Docker socket into an untrusted application container.
- Pin or review base-image and Python dependency updates before release.

## Health and observability

Use the Streamlit process as the liveness signal and monitor the reverse proxy for readiness and error rates. A production wrapper should expose a separate authenticated health endpoint if the platform requires a machine-readable readiness check; do not infer readiness from a user-uploaded analysis.

The built-in telemetry is intentionally privacy-safe: it records durations and bounded outcome flags, not uploaded rows, API keys, or raw prompts. Retain those logs for a defined period and add request identifiers if you need to trace a failure across the UI, model call, and worker.

At minimum, alert on:

- repeated worker timeouts or non-zero exits;
- model API failures and rate-limit responses;
- rising upload/parser errors;
- memory or CPU saturation;
- queue depth or concurrent analyses above the planned limit;
- dependency or image vulnerability findings.

Never log raw uploaded data, masked-column values, secrets, or unredacted model prompts by default. If debugging requires a sample, use synthetic data or obtain explicit consent through a private support channel.

## Release gates

Before a production release:

1. Run the complete unit and UI test suite.
2. Run lint and the security workflow locally or in CI.
3. Run the benchmark only when prompt/model changes justify spending API quota, and record the result in the pull request.
4. Exercise Docker mode with `ADA_TEST_DOCKER=1` on a host that supports it.
5. Verify the image is non-root and the worker cannot reach the network.
6. Review `SECURITY.md`, dependency findings, and the operational configuration.
7. Test a rollback to the previous image or commit.

`bandit` and `pip-audit` should fail the release when they find an actionable issue. If a finding is intentionally accepted, document the package, finding, rationale, owner, and expiry date in the pull request rather than hiding it with a permanent ignore.

## Incident response

If generated code appears to escape the intended boundary, immediately disable public access or switch the deployment to maintenance mode, preserve only privacy-safe logs, rotate the model API key if exposure is possible, and record the exact version and container digest. Do not publish uploaded data or exploit details in a public issue. Use the private GitHub security advisory flow described in `SECURITY.md`.

For a normal analysis failure, capture the app version, file format, question shape, worker error category, and whether Docker mode was active. Reproduce with synthetic data before opening an issue.
