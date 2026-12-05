from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/auth/login"

    def __init__(self, page):
        super().__init__(page)
        self.email = page.get_by_test_id("email")
        self.password = page.get_by_test_id("password")
        self.submit = page.get_by_test_id("login-submit")

    def log_in(self, email: str, password: str):
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()
