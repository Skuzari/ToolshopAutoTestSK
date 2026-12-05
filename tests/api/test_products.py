import pytest

pytestmark = pytest.mark.sanity


def test_product_list_returns_products(products_api):
    response = products_api.list()

    assert response.json().get("data")


def test_single_product_can_be_read(products_api, product):
    response = products_api.get(product["id"])

    assert response.json().get("name") == product["name"]
