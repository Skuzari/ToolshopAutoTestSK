from pages.base_page import BasePage


class ProductPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.name = page.get_by_test_id("product-name")
        self.add_to_cart_button = page.get_by_test_id("add-to-cart")
        self.cart_link = page.get_by_test_id("nav-cart")

    def open_product(self, product_id: str):
        self.page.goto(f"/product/{product_id}")
        self.name.wait_for()
        return self

    def add_to_cart(self):
        self.add_to_cart_button.click()

    def go_to_cart(self):
        self.cart_badge.wait_for()
        self.cart_link.click()
