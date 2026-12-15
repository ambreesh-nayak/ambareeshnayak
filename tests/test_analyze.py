import pytest
from phonenumbers_example import analyze


def test_e164_uk_mobile():
    r = analyze('+447911123456')
    assert r.get('is_valid') is True
    assert r.get('country') in ('United Kingdom', 'Guernsey', 'Jersey', 'Isle of Man')


def test_local_us_with_region():
    r = analyze('202-555-0125', region='US')
    assert 'error' not in r
    assert r.get('is_possible') is True


def test_invalid_number():
    r = analyze('12345', region='US')
    assert r.get('is_valid') is False


def test_returns_region_code():
    r = analyze('+447911123456')
    assert r.get('region') in ('GB', 'GG', 'IM', 'JE')


def test_country_falls_back_to_pycountry_when_geocoder_is_empty(monkeypatch):
    pytest.importorskip('pycountry')
    import phonenumbers_example
    monkeypatch.setattr(phonenumbers_example.geocoder, 'description_for_number', lambda *a, **k: '')
    r = analyze('202-555-0125', region='US')
    assert r.get('region') == 'US'
    assert r.get('country') == 'United States'


def test_country_empty_without_pycountry(monkeypatch):
    import phonenumbers_example
    monkeypatch.setattr(phonenumbers_example.geocoder, 'description_for_number', lambda *a, **k: '')
    monkeypatch.setattr(phonenumbers_example, 'pycountry', None)
    r = analyze('202-555-0125', region='US')
    assert r.get('country') == ''
