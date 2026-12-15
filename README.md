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

`analyze(number, region=None)` returns the E.164, international and national formats, region code, country, validity, number type, carrier and time zones. Pass a `region` code for local numbers, for example `analyze("020 7946 0018", "GB")`.

If `pycountry` is installed, `country` falls back to the ISO country name when the geocoder has none.

## Web app settings

| Variable | Effect |
|---|---|
| `FLASK_DEBUG` | Set to `1`, `true` or `yes` to turn on Flask debug mode. Off by default; never enable it on a public host. |
| `WEBHOOK_SECRET` | Shared secret for `POST /webhook`. Callers must send it in the `X-Webhook-Secret` header. If it is unset, the webhook returns 503. |

```bash
WEBHOOK_SECRET=change-me python3 webapp.py
curl -X POST localhost:5000/webhook -H 'X-Webhook-Secret: change-me' \
     -H 'Content-Type: application/json' -d '{"caller": "+447911123456"}'
```

## Layout

| File | Purpose |
|---|---|
| `phonenumbers_example.py` | Core `analyze` function |
| `incoming_processor.py` | Extracts a number from an incoming call record |
| `webapp.py`, `templates/`, `static/` | Flask app |
| `cli.py` | Command line interface |
| `tests/` | pytest tests |
