# phonenumbers example

Quick example to detect/validate international phone numbers using `phonenumbers` (Google libphonenumber for Python).

Setup (macOS) — recommended using a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Run:

```bash
python3 phonenumbers_example.py
```

IDLE:
- Open `phonenumbers_example.py` in IDLE and press F5 to run.

Notes:
- For local (no +) numbers pass a `region` ISO code to `analyze()`, e.g. `analyze('020 7946 0018', 'GB')`.
- `is_possible_number()` checks length/format plausibility; `is_valid_number()` verifies validity for region/carrier.


Project (end-to-end)
- `phonenumbers_example.py`: core analyzer function `analyze(number, region=None)`
- `cli.py`: interactive CLI for manual testing (run `python3 cli.py`)
- `tests/test_analyze.py`: pytest test suite (run `pytest`)

Run tests
```bash
cd /Users/ambareeshnayak
. .venv/bin/activate
python3 -m pip install -r requirements.txt
pytest -q
```
