import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.progression


def test_empty_registration_form_is_rejected(register_page):
    register_page.open()

    register_page.submit()

    expect(register_page.field_error("email")).to_contain_text("Email is required")
