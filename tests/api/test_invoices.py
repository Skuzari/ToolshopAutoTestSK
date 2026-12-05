"""Prices, totals and invoices."""
import pytest

from utils import data_factory, pricing

pytestmark = pytest.mark.progression
CENT = 0.01


def test_invoice_subtotal_matches_catalogue_prices(create_invoice, two_products):
    lines = [(two_products[0], 2), (two_products[1], 3)]

    invoice = create_invoice(*lines)

    assert float(invoice["subtotal"]) == pytest.approx(pricing.subtotal(lines), abs=CENT)


def test_invoice_total_without_eco_products_has_no_discount(create_invoice, regular_products):
    lines = [(regular_products[0], 1), (regular_products[1], 2)]

    invoice = create_invoice(*lines)

    assert float(invoice["total"]) == pytest.approx(pricing.subtotal(lines), abs=CENT)


def test_invoice_total_applies_the_eco_discount(create_invoice, eco_product):
    lines = [(eco_product, 2)]

    invoice = create_invoice(*lines)

    assert float(invoice["total"]) == pytest.approx(pricing.total(lines), abs=CENT)


def test_stored_invoice_lines_match_the_cart(create_invoice, user_invoices_api, two_products):
    invoice = create_invoice((two_products[0], 1), (two_products[1], 4))

    stored = user_invoices_api.get(invoice["id"]).json()

    lines = {line["product_id"]: (line["quantity"], float(line["unit_price"])) for line in stored["invoicelines"]}
    assert lines == {two_products[0]["id"]: (1, two_products[0]["price"]), two_products[1]["id"]: (4, two_products[1]["price"])}


def test_new_invoice_is_listed_for_its_owner(invoice, user_invoices_api):
    response = user_invoices_api.list()

    assert [item["id"] for item in response.json()["data"]] == [invoice["id"]]


def test_guest_can_create_an_invoice(invoices_api, fill_cart, product, address):
    payload = data_factory.invoice_payload(fill_cart((product, 1)), address) | data_factory.guest_details()

    response = invoices_api.create_guest(payload)

    assert response.status_code == 201


@pytest.mark.parametrize("field", ["billing_street", "billing_city", "billing_country", "payment_method", "cart_id"])
def test_invoice_without_required_field_is_rejected(user, user_invoices_api, fill_cart, product, field):
    payload = data_factory.invoice_payload(fill_cart((product, 1)), user.address)
    del payload[field]

    response = user_invoices_api.create(payload)

    assert response.status_code == 422


def test_unsupported_payment_method_is_rejected(user, user_invoices_api, fill_cart, product):
    payload = data_factory.invoice_payload(fill_cart((product, 1)), user.address, payment_method="barter")

    response = user_invoices_api.create(payload)

    assert response.status_code == 422


def test_malformed_credit_card_fails_the_payment_check(invoices_api):
    details = {"credit_card_number": "1234", "expiration_date": "01/2000", "cvv": "1", "card_holder_name": "Qa User"}

    response = invoices_api.check_payment("credit-card", details)

    assert response.status_code == 422
