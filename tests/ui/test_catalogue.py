import random

import pytest
from playwright.sync_api import expect

from utils.catalog import search_term


@pytest.mark.sanity
def test_search_shows_matching_products(home_page, products_api, product):
    term = search_term(product)
    expected = [p["name"] for p in products_api.search(term).json()["data"]]
    home_page.open()

    home_page.search(term)

    expect(home_page.product_names).to_have_text(expected)


@pytest.mark.sanity
def test_product_page_opens_from_the_list(home_page, product_page):
    home_page.open()

    name = home_page.open_first_available_product()

    expect(product_page.name).to_have_text(name)


@pytest.mark.progression
def test_category_filter_shows_only_that_category(home_page, storefront_names, all_products):
    category_id = random.choice(all_products)["category"]["id"]
    expected = storefront_names(by_category=category_id)
    home_page.open()

    home_page.filter_by_category(category_id)

    expect(home_page.product_names).to_have_text(expected)


@pytest.mark.progression
def test_sorting_by_name_reorders_the_list(home_page, storefront_names):
    expected = storefront_names(sort="name,desc")
    home_page.open()

    home_page.sort_by("name,desc")

    expect(home_page.product_names).to_have_text(expected)
