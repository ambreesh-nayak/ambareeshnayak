import pprint
from phonenumbers_example import analyze


def prompt_loop():
    print("Phone number analyzer — enter blank number to exit")
    while True:
        num = input("Enter phone number (e.g. +447911123456 or 202-555-0125): ").strip()
        if not num:
            break
        region = input("Optional region (ISO 2-letter, e.g. US, GB) or ENTER: ").strip() or None
        result = analyze(num, region=region)
        pprint.pprint(result)


if __name__ == "__main__":
    prompt_loop()
