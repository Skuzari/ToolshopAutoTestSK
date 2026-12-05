import pytest

from utils import data_factory
from utils.order_interceptor import CASH, STUB_INVOICE_NUMBER

pytestmark = pytest.mark.progression


def test_guest_can_complete_checkout(order_interceptor, checkout_page, use_cart, fill_cart, product, address):
    email = data_factory.unique_email()
    use_cart(fill_cart((product, 1)), quantity=1)
    checkout_page.open().proceed_from_cart()
    checkout_page.continue_as_guest(email, "Guest", "Shopper")
    checkout_page.enter_billing_address(address["country"], address["postcode"], address["house_number"])

    checkout_page.pay_cash_on_delivery()
    checkout_page.wait_for_confirmation(STUB_INVOICE_NUMBER)

    assert order_interceptor.summary() == [
        {
            "endpoint": "/invoices/guest",
            "items": [(product["name"], 1)],
            "payment_method": CASH,
            "postal_code": address["postcode"],
            "guest_email": email,
        }
    ]
