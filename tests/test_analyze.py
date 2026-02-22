import pytest
from phonenumbers_example import analyze


def test_e164_uk_mobile():
    r = analyze('+447911123456')
    assert r.get('is_valid') is True
    assert r.get('country') and 'Guernsey' in r.get('country') or 'United Kingdom' in r.get('country')


def test_local_us_with_region():
    r = analyze('202-555-0125', region='US')
    assert 'error' not in r
    assert r.get('is_possible') is True


def test_invalid_number():
    r = analyze('12345', region='US')
    assert r.get('is_valid') is False
