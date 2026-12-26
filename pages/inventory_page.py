"""Product inventory page."""

import math

from playwright.sync_api import Page

from pages.base_page import StorePage


class InventoryPage(StorePage):
    """The product listing shown after a successful login."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = self.by_test("title")
        self.inventory_list = self.by_test("inventory-list")
        self.sort_dropdown = self.by_test("product-sort-container")
        self.active_sort = self.by_test("active-option")
        self.item_names = self.inventory_list.locator("[data-test='inventory-item-name']")
        self.item_prices = self.inventory_list.locator("[data-test='inventory-item-price']")
        self.item_images = self.inventory_list.locator("img")

    def add_item(self, slug: str) -> None:
        self.by_test(f"add-to-cart-{slug}").click()

    def remove_item(self, slug: str) -> None:
        self.by_test(f"remove-{slug}").click()

    def sort_by_price_low_to_high(self) -> None:
        self.sort_dropdown.select_option("lohi")

    def price_amounts(self) -> list[float]:
        self.item_prices.first.wait_for(state="visible")
        amounts = [float(text.removeprefix("$")) for text in self.item_prices.all_inner_texts()]
        if not all(math.isfinite(amount) for amount in amounts):
            raise ValueError("Inventory prices must be finite numbers.")
        return amounts
