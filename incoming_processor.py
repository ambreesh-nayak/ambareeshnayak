import re
from typing import Optional, Dict, Any
import phonenumbers
from phonenumbers import NumberParseException


def _extract_number_text(text: str) -> Optional[str]:
    """Try to extract a phone-like token from free text.

    Returns the first substring containing digits and optional leading '+'.
    """
    if not text:
        return None
    # Find sequences with optional leading + and at least 5 digits
    m = re.search(r"\+?\d[\d \-().]{4,}", text)
    if m:
        # strip spaces and punctuation except leading +
        token = m.group(0)
        token = token.strip()
        # keep leading +, remove other non-digit chars
        if token.startswith('+'):
            return '+' + re.sub(r'\D', '', token[1:])
        return re.sub(r'\D', '', token)
    return None


def process_incoming(call_record: Dict[str, Any], default_region: Optional[str] = None) -> Dict[str, Any]:
    """
    Process an incoming call record and return phone metadata.

    call_record: dict-like object that should contain the caller number in one of
    the common keys: 'caller', 'from', 'phone', 'caller_id', etc., or raw text.

    Returns a dict with keys:
    - raw: original value
    - extracted: token extracted
    - e164: canonical E.164 format (if parseable)
    - country_code: numeric dialing code (int)
    - dialing_prefix: string like '+44'
    - region: ISO region code (e.g., 'GB')
    - country_name: human readable country (via geocoder)
    - national_number: national significant number
    - is_possible, is_valid: booleans
    - error: present when parse failed
    """
    # try to locate a phone string in the record
    raw = None
    for key in ('caller', 'from', 'phone', 'caller_id', 'callerNumber'):
        if key in call_record and call_record.get(key):
            raw = str(call_record.get(key)).strip()
            break

    # fallback: use any string value from the dict
    if raw is None:
        for v in call_record.values():
            if isinstance(v, str) and any(ch.isdigit() for ch in v):
                raw = v.strip()
                break

    result = {'raw': raw}

    extracted = _extract_number_text(raw) if raw else None
    result['extracted'] = extracted

    if not extracted:
        result['error'] = 'no phone number found'
        return result

    # Attempt parse. If extracted starts with + parse with None; else try default_region.
    try:
        if extracted.startswith('+'):
            num = phonenumbers.parse(extracted, None)
        else:
            num = phonenumbers.parse(extracted, default_region)
    except NumberParseException as e:
        # If missing default region, try parse with None by prefixing '+'
        try:
            alt = extracted
            if not alt.startswith('+'):
                alt = '+' + alt
            num = phonenumbers.parse(alt, None)
        except Exception as e2:
            result['error'] = f'parse error: {e2}'
            return result

    # Basic validity checks
    is_possible = phonenumbers.is_possible_number(num)
    is_valid = phonenumbers.is_valid_number(num)

    # Format canonical E.164
    try:
        e164 = phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        e164 = None

    country_code = getattr(num, 'country_code', None)
    dialing_prefix = f'+{country_code}' if country_code else None

    # region and country name
    try:
        region = phonenumbers.region_code_for_number(num)
    except Exception:
        region = None

    try:
        country_name = phonenumbers.geocoder.description_for_number(num, 'en')
    except Exception:
        country_name = None

    # Fallback: if geocoder didn't return a name, try ISO lookup via pycountry
    if not country_name and region:
        try:
            import pycountry

            country = pycountry.countries.get(alpha_2=region.upper())
            if country:
                country_name = country.name
        except Exception:
            # ignore pycountry errors, keep country_name as None
            pass

    national_number = getattr(num, 'national_number', None)

    # region list for the country code (a country code may map to multiple regions)
    try:
        regions_for_code = phonenumbers.region_codes_for_country_code(country_code) if country_code else []
    except Exception:
        regions_for_code = []

    result.update({
        'e164': e164,
        'country_code': country_code,
        'dialing_prefix': dialing_prefix,
        'region': region,
        'country_name': country_name,
        'national_number': str(national_number) if national_number is not None else None,
        'is_possible': is_possible,
        'is_valid': is_valid,
        'regions_for_country_code': regions_for_code,
    })

    return result


if __name__ == '__main__':
    # small CLI smoke test
    samples = [
        {'caller': '+447911123456'},
        {'from': '202-555-0125'},
        {'caller_id': '+918765432109'},
        {'note': 'Caller: (555) 123-4567 reported by PBX'},
    ]
    for s in samples:
        out = process_incoming(s, default_region='US')
        print('---')
        print(s)
        print(out)
