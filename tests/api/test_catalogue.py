"""Pagination, sorting, searching and filtering."""
import random
import uuid

import pytest

from utils.catalog import search_term

pytestmark = pytest.mark.progression


def test_first_page_is_filled_to_the_page_size(products_api):
    page = products_api.list(page=1).json()

    assert len(page["data"]) == min(page["per_page"], page["total"])


def test_requested_page_number_is_returned(products_api):
    page = products_api.list(page=2).json()

    assert page["current_page"] == 2


def test_consecutive_pages_do_not_overlap(products_api):
    first = products_api.list(page=1).json()["data"]
    second = products_api.list(page=2).json()["data"]

    assert {p["id"] for p in first}.isdisjoint(p["id"] for p in second)


def test_pages_add_up_to_the_reported_total(products_api, all_products):
    page = products_api.list(page=1).json()

    assert len({p["id"] for p in all_products}) == page["total"]


def test_page_beyond_the_last_is_empty(products_api):
    last_page = products_api.list().json()["last_page"]

    response = products_api.list(page=last_page + 1)

    assert response.json()["data"] == []


@pytest.mark.parametrize("direction", ["asc", "desc"])
def test_products_sort_by_price(products_api, direction):
    response = products_api.list(sort=f"price,{direction}")

    prices = [p["price"] for p in response.json()["data"]]
    assert prices == sorted(prices, reverse=direction == "desc")


@pytest.mark.parametrize("direction", ["asc", "desc"])
def test_products_sort_by_name(products_api, direction):
    response = products_api.list(sort=f"name,{direction}")

    names = [p["name"].casefold() for p in response.json()["data"]]
    assert names == sorted(names, reverse=direction == "desc")


def test_search_finds_products(products_api, product):
    response = products_api.search(search_term(product))

    assert response.json()["data"]


def test_search_results_all_match_the_term(products_api, product):
    term = search_term(product).lower()

    response = products_api.search(term)

    unrelated = [p["name"] for p in response.json()["data"] if term not in f"{p['name']} {p['description']}".lower()]
    assert unrelated == []


@pytest.mark.parametrize("query", ["zzqxjvkw", "@#$%"], ids=["no-match", "symbols-only"])
def test_search_without_matches_is_empty(products_api, query):
    response = products_api.search(query)

    assert response.json()["data"] == []


def test_filter_by_brand_returns_only_that_brand(products_api, all_products):
    brand_id = random.choice(all_products)["brand"]["id"]

    response = products_api.list(by_brand=brand_id)

    assert {p["brand"]["id"] for p in response.json()["data"]} == {brand_id}


def test_filter_by_category_returns_only_that_category(products_api, all_products):
    category_id = random.choice(all_products)["category"]["id"]

    response = products_api.list(by_category=category_id)

    assert {p["category"]["id"] for p in response.json()["data"]} == {category_id}


def test_filter_by_price_range_respects_the_bounds(products_api, all_products):
    low, high = sorted(p["price"] for p in random.sample(all_products, 2))

    response = products_api.list(between=f"price,{low},{high}")

    outside = [p["price"] for p in response.json()["data"] if not low <= p["price"] <= high]
    assert outside == []


def test_unknown_product_is_not_found(products_api):
    response = products_api.get(uuid.uuid4().hex)

    assert response.status_code == 404
