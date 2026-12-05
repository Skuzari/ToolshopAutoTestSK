from pages.base_page import BasePage


class HomePage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.product_names = page.get_by_test_id("product-name")
        self.search_box = page.get_by_test_id("search-query")
        self.search_button = page.get_by_test_id("search-submit")
        self.sort_select = page.get_by_test_id("sort")

    def open(self):
        super().open()
        self.product_names.first.wait_for()
        return self

    def open_first_available_product(self) -> str:
        """Open the first listed product that is in stock and return its name."""
        card = (
            self.page.locator('a[data-test^="product-"]')
            .filter(has_not=self.page.get_by_test_id("out-of-stock"))
            .first
        )
        name = card.get_by_test_id("product-name").inner_text().strip()
        card.click()
        return name

    def search(self, term: str):
        self.search_box.fill(term)
        self.search_button.click()
        self._wait_for_state("search_completed")

    def sort_by(self, value: str):
        self.sort_select.select_option(value)
        self._wait_for_state("sorting_completed")

    def filter_by_category(self, category_id: str):
        self.page.get_by_test_id(f"category-{category_id}").check()
        self._wait_for_state("filter_completed")

    def _wait_for_state(self, state: str):
        self.page.get_by_test_id(state).wait_for(state="attached")
