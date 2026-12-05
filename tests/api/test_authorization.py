import pytest

from utils import data_factory

pytestmark = pytest.mark.progression


def test_customer_cannot_read_another_customers_invoice(invoice, intruder_invoices_api):
    response = intruder_invoices_api.get(invoice["id"])

    assert response.status_code == 404


def test_invoice_list_hides_other_customers_invoices(invoice, intruder_invoices_api):
    response = intruder_invoices_api.list()

    assert response.json().get("data") == []


def test_customer_cannot_read_another_customers_profile(user, intruder_users_api):
    response = intruder_users_api.get(user.id)

    assert response.status_code == 404


def test_customer_cannot_change_another_customers_profile(user, intruder_users_api):
    response = intruder_users_api.patch(user.id, {"first_name": "Changed"})

    assert response.status_code == 403


def test_customer_cannot_list_all_users(user_api):
    response = user_api.list()

    assert response.status_code == 403


def test_invoices_require_a_token(invoices_api):
    response = invoices_api.list()

    assert response.status_code == 401


def test_creating_an_invoice_requires_a_token(invoices_api, fill_cart, product, address):
    payload = data_factory.invoice_payload(fill_cart((product, 1)), address)

    response = invoices_api.create(payload)

    assert response.status_code == 401
