"""Local synthetic three-tier exercise. No user-supplied numbers enter this app."""
import os

import psycopg
from flask import Flask, jsonify, request

from phonenumbers_example import analyze

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256
# NANP reserves 555-0100 through 555-0199 for fictional use.
_CASES = {"fictional-us": "+12025550123", "too-short": "12"}


def connect():
    return psycopg.connect(
        host=os.environ["PHONE_DB_HOST"],
        dbname="phone_lab",
        user="phone_lab",
        password=os.environ["PHONE_DB_PASSWORD"],
        connect_timeout=3,
        options="-c statement_timeout=3000",
    )


def totals(delta=None):
    with connect() as db:
        if delta is None:
            query = "SELECT passed, failed FROM lab.counts WHERE singleton"
            good, bad = db.execute(query).fetchone()
        else:
            query = """
                UPDATE lab.counts
                SET passed = passed + %s, failed = failed + %s
                WHERE singleton
                RETURNING passed, failed
            """
            good, bad = db.execute(query, delta).fetchone()
    return {"valid": good, "invalid": bad}


@app.after_request
def prevent_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(psycopg.Error)
def storage_unavailable(_error):
    return jsonify(error="storage unavailable"), 503


@app.get("/lab-api/totals")
def read_totals():
    return jsonify(totals())


@app.post("/lab-api/cases/<fixture>")
def run_case(fixture):
    if request.headers.get("X-Phone-Lab") != "synthetic":
        return jsonify(error="local lab header required"), 403
    if request.query_string or request.get_data(cache=False):
        return jsonify(error="the lab accepts a fixture ID only"), 400
    if fixture not in _CASES:
        return jsonify(error="unknown synthetic case"), 404
    valid = analyze(_CASES[fixture], region="US").get("is_valid") is True
    return jsonify(valid=valid, totals=totals((int(valid), int(not valid))))
