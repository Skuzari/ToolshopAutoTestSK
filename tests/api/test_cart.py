import uuid

import pytest


def cart_lines(carts_api, cart_id: str) -> dict[str, int]:
    items = carts_api.get(cart_id).json()["cart_items"]
    return {item["product_id"]: item["quantity"] for item in items}


@pytest.mark.sanity
def test_cart_can_be_created(carts_api):
    response = carts_api.create()

    assert response.status_code == 201


@pytest.mark.progression
def test_added_product_appears_in_the_cart(carts_api, cart_id, product):
    carts_api.add_item(cart_id, product["id"], 2)

    assert cart_lines(carts_api, cart_id) == {product["id"]: 2}


@pytest.mark.progression
def test_adding_the_same_product_accumulates_quantity(carts_api, fill_cart, product):
    cart_id = fill_cart((product, 2))

    carts_api.add_item(cart_id, product["id"], 3)

    assert cart_lines(carts_api, cart_id) == {product["id"]: 5}


@pytest.mark.progression
def test_quantity_can_be_updated(carts_api, fill_cart, product):
    cart_id = fill_cart((product, 1))

    carts_api.update_quantity(cart_id, product["id"], 4)

    assert cart_lines(carts_api, cart_id) == {product["id"]: 4}


@pytest.mark.progression
def test_removed_product_leaves_the_others(carts_api, fill_cart, two_products):
    removed, kept = two_products
    cart_id = fill_cart((removed, 1), (kept, 2))

    carts_api.remove_item(cart_id, removed["id"])

    assert cart_lines(carts_api, cart_id) == {kept["id"]: 2}


@pytest.mark.progression
def test_deleted_cart_is_gone(carts_api, cart_id):
    carts_api.delete(cart_id)

    response = carts_api.get(cart_id)

    assert response.status_code == 404


@pytest.mark.progression
@pytest.mark.parametrize("quantity", [0, -1, 100], ids=["zero", "negative", "above-maximum"])
def test_invalid_quantity_is_rejected(carts_api, cart_id, product, quantity):
    response = carts_api.add_item(cart_id, product["id"], quantity)

    assert response.status_code == 422


@pytest.mark.progression
def test_unknown_product_cannot_be_added(carts_api, cart_id):
    response = carts_api.add_item(cart_id, uuid.uuid4().hex, 1)

    assert response.status_code == 422


@pytest.mark.progression
def test_unknown_cart_cannot_be_filled(carts_api, product):
    response = carts_api.add_item(uuid.uuid4().hex, product["id"], 1)

    assert response.status_code == 404
