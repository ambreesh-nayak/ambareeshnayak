import pytest

import webapp

SECRET = 'test-secret'


@pytest.fixture
def client():
    webapp.app.config['TESTING'] = True
    with webapp.app.test_client() as c:
        yield c


@pytest.mark.parametrize('value', [None, '', '0', 'false', 'no', 'off'])
def test_debug_off_by_default(monkeypatch, value):
    if value is None:
        monkeypatch.delenv('FLASK_DEBUG', raising=False)
    else:
        monkeypatch.setenv('FLASK_DEBUG', value)
    assert webapp.debug_enabled() is False


@pytest.mark.parametrize('value', ['1', 'true', 'TRUE', 'yes'])
def test_debug_enabled_via_env(monkeypatch, value):
    monkeypatch.setenv('FLASK_DEBUG', value)
    assert webapp.debug_enabled() is True


def test_webhook_refuses_when_secret_not_configured(monkeypatch, client):
    monkeypatch.delenv('WEBHOOK_SECRET', raising=False)
    r = client.post('/webhook', json={'caller': '+447911123456'})
    assert r.status_code == 503


def test_webhook_rejects_missing_secret(monkeypatch, client):
    monkeypatch.setenv('WEBHOOK_SECRET', SECRET)
    r = client.post('/webhook', json={'caller': '+447911123456'})
    assert r.status_code == 401


def test_webhook_rejects_wrong_secret(monkeypatch, client):
    monkeypatch.setenv('WEBHOOK_SECRET', SECRET)
    r = client.post('/webhook', json={'caller': '+447911123456'},
                    headers={'X-Webhook-Secret': 'wrong'})
    assert r.status_code == 401


def test_webhook_accepts_correct_secret(monkeypatch, client):
    monkeypatch.setenv('WEBHOOK_SECRET', SECRET)
    r = client.post('/webhook', json={'caller': '+447911123456'},
                    headers={'X-Webhook-Secret': SECRET})
    assert r.status_code == 200
    assert b'+447911123456' in r.data


def test_webhook_missing_payload_with_correct_secret(monkeypatch, client):
    monkeypatch.setenv('WEBHOOK_SECRET', SECRET)
    r = client.post('/webhook', data='', headers={'X-Webhook-Secret': SECRET})
    assert r.status_code == 400


def test_analyze_form_shows_region(client):
    r = client.post('/analyze', data={'number': '202-555-0125', 'region': 'US'})
    assert r.status_code == 200
    assert b'region' in r.data


def test_api_analyze_includes_region(client):
    r = client.post('/api/analyze', json={'number': '+447911123456'})
    assert r.status_code == 200
    assert r.get_json()['region'] in ('GB', 'GG', 'IM', 'JE')


def test_api_analyze_missing_number(client):
    r = client.post('/api/analyze', json={})
    assert r.status_code == 400
