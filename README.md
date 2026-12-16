# Phone number analyzer

A small Python tool that validates international phone numbers with [`phonenumbers`](https://pypi.org/project/phonenumbers/), the Python port of Google's libphonenumber. It works as a library, a CLI and a Flask web app.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Use it

```bash
python3 cli.py          # interactive prompt
python3 webapp.py       # web app and JSON API
python3 -m pytest       # tests
```

`analyze(number, region=None)` returns the E.164, international and national formats, country, validity, number type, carrier and time zones. Pass a `region` code for local numbers, for example `analyze("202-555-0125", "US")`. The original CLI and Flask app do not use a database. Keep the unauthenticated development server on loopback; do not use customer data in this lab.

## Layout

| File | Purpose |
|---|---|
| `phonenumbers_example.py` | Core `analyze` function |
| `incoming_processor.py` | Extracts a number from an incoming call record |
| `webapp.py`, `templates/`, `static/` | Flask app |
| `cli.py` | Command line interface |
| `tests/` | pytest tests |

## Optional local three-tier lab

```text
Browser → NGINX static UI → Flask synthetic-case API → PostgreSQL counters
```

This demonstrates a real data tier without recording callers or their lookup history. The lab accepts only built-in fixture IDs, has no free-text input, and stores exactly one row with valid/invalid totals. The original analyzer is not routed through the lab. Only the presentation tier has a host port, bound to loopback. NGINX can access the API network but cannot join the PostgreSQL network.

Requires Docker Compose and OpenSSL. Start with a fresh lab volume:

```bash
export PHONE_ADMIN_PASSWORD="$(openssl rand -hex 24)"
export PHONE_DB_PASSWORD="$(openssl rand -hex 24)"
docker compose -f compose.lab.yml up --build -d
# Open http://127.0.0.1:8088 and click both synthetic cases.
curl -fsS http://127.0.0.1:8088/lab-api/totals
docker compose -f compose.lab.yml restart api
curl -fsS http://127.0.0.1:8088/lab-api/totals  # totals survive an API restart
docker compose -f compose.lab.yml down --volumes  # intentionally clears lab data
unset PHONE_ADMIN_PASSWORD PHONE_DB_PASSWORD
```

Use the same passwords when restarting an existing volume; database initialization only runs on an empty volume. Keep this on a trusted local machine. The lab does not implement identity or TLS and is not a production deployment. The API uses a non-admin database role limited to reading and incrementing the two columns. Image tags and transitive Python dependencies are not digest/hash locked.

In a fresh lab, `bash lab/smoke.sh` exercises the static UI response, both fixture cases, the rejection of request data, and persistence after API/database restart. GitHub Actions runs this smoke test on pull requests.
