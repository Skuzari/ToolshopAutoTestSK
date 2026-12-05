"""Browser configuration. The browser is shared per worker; context and page are new per test."""
import json

import allure
import pytest
from playwright.sync_api import expect

from api.invoices_client import InvoicesClient
from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from pages.register_page import RegisterPage
from utils.catalog import STOREFRONT_PRICE_RANGE, is_on_storefront
from utils.order_interceptor import OrderInterceptor
from utils.setup import SetupError, expect_status

UI_TIMEOUT_MS = 10_000
expect.set_options(timeout=UI_TIMEOUT_MS)


@pytest.fixture(scope="session")
def base_url(settings):
    return settings.web_url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1366, "height": 900},
        "locale": "en-US",
        # A service worker could send requests that bypass interception.
        "service_workers": "block",
    }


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
def order_interceptor(context, carts_api):
    return OrderInterceptor(context, carts_api)


@pytest.fixture
def saved_orders(http, user):
    """Reads, through the API, the orders actually stored for the test's fresh user."""

    def read() -> list[dict]:
        return expect_status(InvoicesClient(http, user.token).list(), 200).json()["data"]

    return read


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
        low, high = STOREFRONT_PRICE_RANGE
        defaults = {"page": 0, "between": f"price,{low},{high}", "is_rental": "false"}
        response = expect_status(products_api.list(**defaults, **params), 200)
        found = [p["name"] for p in response.json()["data"]]
        if not found:
            # An empty expectation would let an empty page pass.
            raise SetupError(f"The API returned no storefront products for {params}.")
        return found

    return names


@pytest.fixture
def storefront_product(all_products, rng) -> dict:
    return rng.choice([p for p in all_products if is_on_storefront(p)])
