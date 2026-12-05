import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.sanity


def test_customer_can_buy_a_product(home_page, product_page, checkout_page, user):
    home_page.open().open_first_available_product()
    product_page.add_to_cart()
    product_page.go_to_cart()
    checkout_page.proceed_from_cart()
    checkout_page.sign_in(user.email, user.password)
    checkout_page.enter_billing_address(user.address["country"], user.address["postcode"], user.address["house_number"])

    checkout_page.pay_cash_on_delivery()

    expect(checkout_page.confirmation).to_contain_text(re.compile(r"INV-\d+"))
