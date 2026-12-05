from playwright.sync_api import Page


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.cart_badge = page.get_by_test_id("cart-quantity")

    def open(self):
        self.page.goto(self.path)
        return self

    def wait_for_address_lookup(self):
        """Street, city and state are filled by the postcode lookup."""
        self.page.wait_for_function(
            """() => ['street', 'city', 'state'].every(
                   field => document.querySelector(`[data-test="${field}"]`)?.value)"""
        )
