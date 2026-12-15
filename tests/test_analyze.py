import pytest
from phonenumbers_example import analyze


def test_e164_uk_mobile():
    r = analyze('+447911123456')
    assert r.get('is_valid') is True
    country = r.get('country')
    assert country and ('Guernsey' in country or 'United Kingdom' in country)


def test_local_us_with_region():
    r = analyze('202-555-0125', region='US')
    assert 'error' not in r
    assert r.get('is_possible') is True


def test_invalid_number():
    r = analyze('12345', region='US')
    assert r.get('is_valid') is False
