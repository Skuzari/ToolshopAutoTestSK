import pytest
from playwright.sync_api import expect

from utils import pricing


@pytest.mark.progression
def test_cart_shows_the_correct_total(checkout_page, use_cart, fill_cart, regular_products):
    lines = [(regular_products[0], 2), (regular_products[1], 3)]
    use_cart(fill_cart(*lines), quantity=5)

    checkout_page.open()

    expect(checkout_page.cart_total).to_have_text(f"${pricing.total(lines):,.2f}")
