"""Browser configuration. The browser is shared per worker; context and page are new per test."""
import json

import allure
import pytest
from playwright.sync_api import expect

from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from pages.register_page import RegisterPage

UI_TIMEOUT_MS = 10_000
expect.set_options(timeout=UI_TIMEOUT_MS)


@pytest.fixture(scope="session")
def base_url(settings):
    return settings.web_url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1366, "height": 900}, "locale": "en-US"}


@pytest.fixture(scope="session", autouse=True)
def test_id_attribute(playwright):
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def page(page, request):
    page.set_default_timeout(UI_TIMEOUT_MS)
    yield page
    report = getattr(request.node, "report_call", None)
    if report and report.failed:
        allure.attach(page.screenshot(full_page=True), "failure", allure.attachment_type.PNG)


@pytest.fixture
def home_page(page):
    return HomePage(page)


@pytest.fixture
def product_page(page):
    return ProductPage(page)


@pytest.fixture
def login_page(page):
    return LoginPage(page)


@pytest.fixture
def register_page(page):
    return RegisterPage(page)


@pytest.fixture
def checkout_page(page):
    return CheckoutPage(page)


@pytest.fixture
def use_cart(page):
    """Hand a cart prepared through the API to the browser, once."""

    def use(cart_id: str, quantity: int):
        state = json.dumps({"cart_id": cart_id, "cart_quantity": str(quantity)})
        page.add_init_script(
            f"""if (!sessionStorage.getItem('qa_seeded')) {{
                    Object.entries({state}).forEach(([k, v]) => sessionStorage.setItem(k, v));
                    sessionStorage.setItem('qa_seeded', '1');
                }}"""
        )

    return use


@pytest.fixture
def storefront_names(products_api):
    """Product names the home page should show for a given filter or sort."""

    def names(**params) -> list[str]:
        defaults = {"page": 0, "between": "price,1,100", "is_rental": "false"}
        return [p["name"] for p in products_api.list(**defaults, **params).json()["data"]]

    return names
