from pages.base_page import BasePage


class RegisterPage(BasePage):
    path = "/auth/register"

    def __init__(self, page):
        super().__init__(page)
        self.submit_button = page.get_by_test_id("register-submit")

    def submit(self):
        self.submit_button.click()

    def field_error(self, field: str):
        return self.page.get_by_test_id(f"{field}-error")
