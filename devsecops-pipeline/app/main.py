"""Flask app factory and routes."""

import os

from flask import Flask, jsonify, request

from app.auth import require_api_key
from app.store import NoteStore

MAX_TITLE = 200
MAX_BODY = 10_000


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        API_KEY=os.environ.get("NOTES_API_KEY", ""),
        DATABASE=os.environ.get("NOTES_DB", "notes.db"),
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    if config:
        app.config.update(config)

    store = NoteStore(app.config["DATABASE"])

    @app.after_request
    def security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["Content-Security-Policy"] = "default-src 'none'"
        return resp

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/notes")
    @require_api_key
    def list_notes():
        return jsonify(store.list(request.args.get("q", "")[:MAX_TITLE]))

    @app.post("/notes")
    @require_api_key
    def create_note():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="body must be a JSON object"), 400
        title, body = data.get("title"), data.get("body", "")
        if not isinstance(title, str) or not title.strip():
            return jsonify(error="title is required"), 400
        if not isinstance(body, str):
            return jsonify(error="body must be a string"), 400
        if len(title) > MAX_TITLE or len(body) > MAX_BODY:
            return jsonify(error="title or body too long"), 400
        return jsonify(store.create(title.strip(), body)), 201

    @app.get("/notes/<int:note_id>")
    @require_api_key
    def get_note(note_id):
        note = store.get(note_id)
        return (jsonify(note), 200) if note else (jsonify(error="not found"), 404)

    @app.delete("/notes/<int:note_id>")
    @require_api_key
    def delete_note(note_id):
        return ("", 204) if store.delete(note_id) else (jsonify(error="not found"), 404)

    return app
