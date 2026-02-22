import pytest
from incoming_processor import process_incoming


def test_extract_plus_number():
    rec = {'caller': '+447911123456'}
    out = process_incoming(rec)
    assert out['extracted'] == '+447911123456'
    assert out['e164'] == '+447911123456'
    assert out['is_valid'] is True


def test_local_number_with_default_region():
    rec = {'from': '202-555-0125'}
    out = process_incoming(rec, default_region='US')
    assert out['region'] == 'US'
    assert out['country_code'] == 1
    assert out['is_valid'] is True


def test_fallback_iso_name(monkeypatch):
    # Supply a number in a region where geocoder might be empty but region is set
    rec = {'caller': '+447911123456'}
    out = process_incoming(rec)
    # country_name may be provided by geocoder; at minimum region should be present
    assert out.get('region') in ('GB', 'GG', 'IM', 'JE')


def test_no_number_found():
    rec = {'note': 'no digits here'}
    out = process_incoming(rec)
    assert 'error' in out
