"""Unique test data generated during the run. Nothing here is stored in the repository."""
import random
import secrets
import string
import uuid

COUNTRY = "NL"


def unique_email() -> str:
    return f"qa.{uuid.uuid4().hex}@example.com"


def strong_password() -> str:
    return f"Aa1!{secrets.token_urlsafe(18)}"


def postcode_input() -> tuple[str, str]:
    """A random, well-formed Dutch postcode and house number."""
    letters = "".join(random.choices(string.ascii_uppercase, k=2))
    return f"{random.randint(1000, 9999)}{letters}", str(random.randint(1, 200))


def user_payload(address: dict) -> dict:
    return {
        "first_name": "Qa",
        "last_name": f"User{''.join(random.choices(string.ascii_lowercase, k=8))}",
        "address": {
            "street": address["street"],
            "house_number": address["house_number"],
            "city": address["city"],
            "state": address["state"],
            "country": address["country"],
            "postal_code": address["postcode"],
        },
        "phone": f"06{random.randint(10_000_000, 99_999_999)}",
        "dob": f"{random.randint(1970, 2000)}-0{random.randint(1, 9)}-1{random.randint(0, 9)}",
        "email": unique_email(),
        "password": strong_password(),
    }


def invoice_payload(cart_id: str, address: dict, payment_method: str = "cash-on-delivery") -> dict:
    return {
        "billing_street": address["street"],
        "billing_city": address["city"],
        "billing_state": address["state"],
        "billing_country": address["country"],
        "billing_postal_code": address["postcode"],
        "payment_method": payment_method,
        "payment_details": {},
        "cart_id": cart_id,
    }


def guest_details() -> dict:
    return {"guest_email": unique_email(), "guest_first_name": "Guest", "guest_last_name": "Shopper"}
