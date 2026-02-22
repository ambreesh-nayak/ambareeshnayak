import phonenumbers
from phonenumbers import geocoder, carrier, timezone, NumberParseException, PhoneNumberFormat, format_number


def analyze(number_str, region=None):
    try:
        num = phonenumbers.parse(number_str, region)
    except NumberParseException as e:
        return {"error": str(e)}

    # Resolve a readable name for the returned number type (some versions return int)
    number_type_val = phonenumbers.number_type(num)
    TYPE_MAP = {
        0: "FIXED_LINE",
        1: "MOBILE",
        2: "FIXED_LINE_OR_MOBILE",
        3: "TOLL_FREE",
        4: "PREMIUM_RATE",
        5: "SHARED_COST",
        6: "VOIP",
        7: "PERSONAL_NUMBER",
        8: "PAGER",
        9: "UAN",
        10: "VOICEMAIL",
    }
    number_type_name = TYPE_MAP.get(number_type_val, str(number_type_val))

    return {
        "input": number_str,
        "e164": format_number(num, PhoneNumberFormat.E164),
        "international": format_number(num, PhoneNumberFormat.INTERNATIONAL),
        "national": format_number(num, PhoneNumberFormat.NATIONAL),
        "country": geocoder.description_for_number(num, "en"),
        "is_possible": phonenumbers.is_possible_number(num),
        "is_valid": phonenumbers.is_valid_number(num),
        "type": number_type_name,
        "carrier": carrier.name_for_number(num, "en"),
        "timezones": timezone.time_zones_for_number(num),
    }


if __name__ == "__main__":
    samples = [
        "+447911123456",      # UK mobile (example)
        "202-555-0125",       # US number w/ region
        "+918765432109",      # India mobile (example)
    ]
    for s in samples:
        # For ambiguous/local formats you can pass region, e.g. analyze("020 7946 0018", "GB")
        result = analyze(s, region=None)
        if "error" in result:
            print(f"Error parsing {s}: {result['error']}\n")
        else:
            print("---------------")
            for k, v in result.items():
                print(f"{k}: {v}")
            print()
