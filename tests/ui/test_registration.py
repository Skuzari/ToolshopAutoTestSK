import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.progression


def test_empty_registration_form_is_rejected(register_page):
    register_page.open()

    register_page.submit()

    expect(register_page.field_error("email")).to_contain_text("Email is required")


def test_visitor_can_register(register_page, users_api, new_user_payload):
    register_page.open()

    register_page.register(new_user_payload)
    register_page.wait_until_registered()

    response = users_api.login(new_user_payload["email"], new_user_payload["password"])
    assert response.status_code == 200

