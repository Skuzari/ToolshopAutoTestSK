from pages.base_page import BasePage


class RegisterPage(BasePage):
    path = "/auth/register"

    def __init__(self, page):
        super().__init__(page)
        self.submit_button = page.get_by_test_id("register-submit")

    def register(self, customer: dict):
        address = customer["address"]
        self.page.get_by_test_id("first-name").fill(customer["first_name"])
        self.page.get_by_test_id("last-name").fill(customer["last_name"])
        self.page.get_by_test_id("dob").fill(customer["dob"])
        self.page.get_by_test_id("country").select_option(address["country"])
        self.page.get_by_test_id("postal_code").fill(address["postal_code"])
        self.page.get_by_test_id("house_number").fill(address["house_number"])
        self.wait_for_address_lookup()
        self.page.get_by_test_id("phone").fill(customer["phone"])
        self.page.get_by_test_id("email").fill(customer["email"])
        self.page.get_by_test_id("password").fill(customer["password"])
        self.submit()

    def wait_until_registered(self):
        """A successful registration redirects to the login page."""
        self.page.wait_for_url("**/auth/login")

    def submit(self):
        self.submit_button.click()

    def field_error(self, field: str):
        return self.page.get_by_test_id(f"{field}-error")
