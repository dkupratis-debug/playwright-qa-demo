"""Shared page-object behavior."""

from playwright.sync_api import Locator, Page


class BasePage:
    """A page that locates elements by Sauce Demo's data-test attributes."""

    def __init__(self, page: Page) -> None:
        self.page = page

    def by_test(self, name: str) -> Locator:
        return self.page.locator(f"[data-test='{name}']")


class StorePage(BasePage):
    """A signed-in page. These pages share the header, menu, and cart."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cart_link = self.by_test("shopping-cart-link")
        self.cart_badge = self.by_test("shopping-cart-badge")
        # data-test="open-menu" is the icon. The button above it receives the click.
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = self.by_test("logout-sidebar-link")

    def open_cart(self) -> None:
        self.cart_link.click()

    def logout(self) -> None:
        self.menu_button.click()
        self.logout_link.click()
