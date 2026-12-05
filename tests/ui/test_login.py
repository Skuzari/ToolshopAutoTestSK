import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.sanity


def test_customer_can_log_in(login_page, page, user):
    login_page.open()

    login_page.log_in(user.email, user.password)

    expect(page).to_have_url(re.compile(r"/account$"))
