import pytest

from app import create_app

KEY = "test-key-not-a-secret"


@pytest.fixture
def client():
    app = create_app({"API_KEY": KEY, "DATABASE": ":memory:", "TESTING": True})
    return app.test_client()


def auth(key=KEY):
    return {"X-API-Key": key}


def test_health_is_public(client):
    assert client.get("/health").get_json() == {"status": "ok"}


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong"}, {"X-API-Key": ""}])
def test_notes_need_a_valid_key(client, headers):
    assert client.get("/notes", headers=headers).status_code == 401


def test_empty_server_key_locks_everything():
    app = create_app({"API_KEY": "", "DATABASE": ":memory:"})
    assert app.test_client().get("/notes", headers=auth("")).status_code == 401


def test_create_get_list_delete(client):
    created = client.post("/notes", json={"title": "First", "body": "hello"}, headers=auth())
    assert created.status_code == 201
    note = created.get_json()
    assert note["title"] == "First"

    assert client.get(f"/notes/{note['id']}", headers=auth()).get_json()["body"] == "hello"
    assert [n["id"] for n in client.get("/notes", headers=auth()).get_json()] == [note["id"]]

    assert client.delete(f"/notes/{note['id']}", headers=auth()).status_code == 204
    assert client.get(f"/notes/{note['id']}", headers=auth()).status_code == 404


def test_search_is_not_injectable(client):
    client.post("/notes", json={"title": "keep me"}, headers=auth())
    resp = client.get("/notes", query_string={"q": "' OR 1=1 --"}, headers=auth())
    assert resp.get_json() == []
    assert len(client.get("/notes", headers=auth()).get_json()) == 1


@pytest.mark.parametrize(
    "payload",
    [None, [], {"body": "no title"}, {"title": "   "}, {"title": 5}, {"title": "x", "body": 1},
     {"title": "x" * 201}],
)
def test_bad_input_is_rejected(client, payload):
    resp = client.post("/notes", json=payload, headers=auth())
    assert resp.status_code == 400


def test_security_headers(client):
    resp = client.get("/health")
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
