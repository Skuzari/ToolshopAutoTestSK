from datetime import date

import pytest

pytestmark = pytest.mark.progression


def test_valid_registration_creates_an_account(users_api, new_user_payload):
    response = users_api.register(new_user_payload)

    assert response.status_code == 201


@pytest.mark.parametrize("field", ["first_name", "last_name", "email", "password"])
def test_missing_required_field_is_rejected(users_api, new_user_payload, field):
    del new_user_payload[field]

    response = users_api.register(new_user_payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "weak_password",
    ["Ab1!", "alllowercase1!", "ALLUPPERCASE1!", "NoDigitsHere!", "NoSymbols123"],
    ids=["too-short", "no-uppercase", "no-lowercase", "no-digit", "no-symbol"],
)
def test_weak_password_is_rejected(users_api, new_user_payload, weak_password):
    new_user_payload["password"] = weak_password

    response = users_api.register(new_user_payload)

    assert response.status_code == 422


def test_underage_customer_is_rejected(users_api, new_user_payload):
    new_user_payload["dob"] = f"{date.today().year - 10}-01-15"

    response = users_api.register(new_user_payload)

    assert response.status_code == 422


def test_postcode_not_matching_the_country_is_rejected(users_api, new_user_payload):
    new_user_payload["address"]["postal_code"] = "ABCDE"

    response = users_api.register(new_user_payload)

    assert response.status_code == 422


def test_duplicate_email_is_a_conflict(users_api, new_user_payload, user):
    new_user_payload["email"] = user.email

    response = users_api.register(new_user_payload)

    assert response.status_code == 409
