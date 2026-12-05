import pytest

from utils.order_interceptor import CASH, STUB_INVOICE_NUMBER

pytestmark = pytest.mark.sanity


def test_customer_can_complete_checkout(
    order_interceptor, home_page, product_page, checkout_page, user, saved_orders
):
    name = home_page.open().open_first_available_product()
    product_page.add_to_cart()
    product_page.go_to_cart()
    checkout_page.proceed_from_cart()
    checkout_page.sign_in(user.email, user.password)
    checkout_page.enter_billing_address(user.address["country"], user.address["postcode"], user.address["house_number"])

    checkout_page.pay_cash_on_delivery()
    checkout_page.wait_for_confirmation(STUB_INVOICE_NUMBER)

    assert {"attempted": order_interceptor.summary(), "saved": saved_orders()} == {
        "attempted": [
            {
                "endpoint": "/invoices",
                "items": [(name, 1)],
                "payment_method": CASH,
                "postal_code": user.address["postcode"],
                "guest_email": None,
            }
        ],
        "saved": [],
    }
