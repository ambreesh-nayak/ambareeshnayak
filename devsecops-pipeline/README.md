# DevSecOps pipeline: Notes API

A small notes service protected by an API key, used to show a security-first
CI/CD pipeline. Every push or pull request that touches this folder runs unit
tests and seven security checks in GitHub Actions. The `release-gate` job only
passes when all of them pass, so a serious finding blocks the release.

## The pipeline

| # | Check | Tool | Fails the build when |
|---|-------|------|----------------------|
| 1 | Secret scanning | Gitleaks (full git history) | any credential is found |
| 2 | SAST | Bandit | a medium or higher severity issue is found |
| 3 | SAST | Semgrep (Python, Flask, secrets packs) | any rule matches |
| 4 | SAST | CodeQL (security-extended) | an error-level finding is reported |
| 5 | Dependency scanning | pip-audit | a pinned dependency has a known CVE |
| 6 | Dockerfile linting | Hadolint | a warning or error is reported |
| 7 | Container scanning | Trivy | a fixable HIGH or CRITICAL CVE is in the image |

Supply-chain hardening in the workflow itself:

- Third-party actions are pinned to full commit SHAs.
- The workflow token is read-only; only the CodeQL job can write security events.
- Checkout does not keep credentials, and downloaded tools are checksum verified.
- Scanner versions are pinned so results are reproducible.

## The app

- `GET /health` is public. Every `/notes` route needs the `X-API-Key` header.
- The key comes from the `NOTES_API_KEY` environment variable and is compared in
  constant time. If no key is set, every protected request is refused.
- SQLite queries are parameterised, input is validated, request bodies are
  capped at 64 KB, and responses carry hardening headers.
- The container runs as a non-root user under gunicorn.

## Run it locally

```bash
cd devsecops-pipeline
pip install -r requirements-dev.txt
pytest -q

export NOTES_API_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
gunicorn wsgi:app
curl -H "X-API-Key: $NOTES_API_KEY" -H 'Content-Type: application/json' \
     -d '{"title": "hello", "body": "first note"}' localhost:8000/notes
```

Or with Docker:

```bash
docker build -t notes-api devsecops-pipeline
docker run -p 8000:8000 -e NOTES_API_KEY=change-me notes-api
```
