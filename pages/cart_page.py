"""Shopping cart page."""

import re

from playwright.sync_api import Locator, Page

from pages.base_page import StorePage


class CartPage(StorePage):
    """The cart, reached from the header cart link."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = self.by_test("title")
        self.cart_list = self.by_test("cart-list")
        self.items = self.cart_list.locator("[data-test='inventory-item']")
        self.checkout_button = self.by_test("checkout")

    def item_named(self, name: str) -> Locator:
        return self.items.filter(
            has=self.page.locator(
                "[data-test='inventory-item-name']",
                has_text=re.compile(rf"^{re.escape(name)}$"),
            )
        )

    def remove_item(self, slug: str) -> None:
        self.by_test(f"remove-{slug}").click()

    def checkout(self) -> None:
        self.checkout_button.click()
