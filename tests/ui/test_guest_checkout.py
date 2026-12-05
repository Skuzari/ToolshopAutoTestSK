import re

import pytest
from playwright.sync_api import expect

from utils import data_factory

pytestmark = pytest.mark.progression


def test_guest_can_check_out(checkout_page, use_cart, fill_cart, product, address):
    use_cart(fill_cart((product, 1)), quantity=1)
    checkout_page.open().proceed_from_cart()
    checkout_page.continue_as_guest(data_factory.unique_email(), "Guest", "Shopper")
    checkout_page.enter_billing_address(address["country"], address["postcode"], address["house_number"])

    checkout_page.pay_cash_on_delivery()

    expect(checkout_page.confirmation).to_contain_text(re.compile(r"INV-\d+"))
