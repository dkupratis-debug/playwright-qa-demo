"""Checkout information, overview, and completion pages."""

from playwright.sync_api import Page

from pages.base_page import StorePage


class CheckoutPage(StorePage):
    """Checkout from customer information through the thank-you page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = self.by_test("title")
        self.first_name = self.by_test("firstName")
        self.last_name = self.by_test("lastName")
        self.postal_code = self.by_test("postalCode")
        self.continue_button = self.by_test("continue")
        self.finish_button = self.by_test("finish")
        self.error = self.by_test("error")
        self.item_names = self.by_test("inventory-item-name")
        self.subtotal = self.by_test("subtotal-label")
        self.complete_header = self.by_test("complete-header")
        self.complete_text = self.by_test("complete-text")

    def fill_information(
        self,
        *,
        first_name: str | None = None,
        last_name: str | None = None,
        postal_code: str | None = None,
    ) -> None:
        if first_name is not None:
            self.first_name.fill(first_name)
        if last_name is not None:
            self.last_name.fill(last_name)
        if postal_code is not None:
            self.postal_code.fill(postal_code)

    def continue_checkout(self) -> None:
        self.continue_button.click()

    def finish(self) -> None:
        self.finish_button.click()
