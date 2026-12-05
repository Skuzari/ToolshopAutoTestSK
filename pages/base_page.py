from playwright.sync_api import Page


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.cart_badge = page.get_by_test_id("cart-quantity")

    def open(self):
        self.page.goto(self.path)
        return self
