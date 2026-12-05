"""The checkout wizard: cart, sign-in, billing address and payment."""
from pages.base_page import BasePage


class CheckoutPage(BasePage):
    path = "/checkout"

    def __init__(self, page):
        super().__init__(page)
        self.cart_total = page.get_by_test_id("cart-total")
        self.confirmation = page.locator("#order-confirmation")

    def proceed_from_cart(self):
        self.page.get_by_test_id("proceed-1").click()

    def sign_in(self, email: str, password: str):
        self.page.get_by_test_id("email").fill(email)
        self.page.get_by_test_id("password").fill(password)
        self.page.get_by_test_id("login-submit").click()
        self.page.get_by_test_id("proceed-2").click()

    def continue_as_guest(self, email: str, first_name: str, last_name: str):
        self.page.get_by_role("tab", name="Continue as Guest").click()
        self.page.get_by_test_id("guest-email").fill(email)
        self.page.get_by_test_id("guest-first-name").fill(first_name)
        self.page.get_by_test_id("guest-last-name").fill(last_name)
        self.page.get_by_test_id("guest-submit").click()
        self.page.get_by_test_id("proceed-2-guest").click()

    def enter_billing_address(self, country: str, postcode: str, house_number: str):
        self.page.get_by_test_id("country").select_option(country)
        self.page.get_by_test_id("postal_code").fill(postcode)
        self.page.get_by_test_id("house_number").fill(house_number)
        # Street, city and state are filled by the postcode lookup.
        self.page.wait_for_function(
            """() => ['street', 'city', 'state'].every(
                   field => document.querySelector(`[data-test="${field}"]`)?.value)"""
        )
        self.page.get_by_test_id("proceed-3").click()

    def pay_cash_on_delivery(self):
        """The first click validates the payment, the second one places the order."""
        self.page.get_by_test_id("payment-method").select_option("cash-on-delivery")
        self.page.get_by_test_id("finish").click()
        self.page.get_by_test_id("payment-success-message").wait_for()
        self.page.get_by_test_id("finish").click()
