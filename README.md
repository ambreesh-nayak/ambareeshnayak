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

`analyze(number, region=None)` returns the E.164, international and national formats, country, validity, number type, carrier and time zones. Pass a `region` code for local numbers, for example `analyze("020 7946 0018", "GB")`.

## Layout

| File | Purpose |
|---|---|
| `phonenumbers_example.py` | Core `analyze` function |
| `incoming_processor.py` | Extracts a number from an incoming call record |
| `webapp.py`, `templates/`, `static/` | Flask app |
| `cli.py` | Command line interface |
| `tests/` | pytest tests |
