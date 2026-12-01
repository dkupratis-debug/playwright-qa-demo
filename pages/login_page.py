"""Login page."""

from playwright.sync_api import Page

from pages.base_page import BasePage


class LoginPage(BasePage):
    """The Swag Labs login form."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username = self.by_test("username")
        self.password = self.by_test("password")
        self.login_button = self.by_test("login-button")
        self.error = self.by_test("error")

    def open(self) -> None:
        self.page.goto("/")
        self.login_button.wait_for(state="visible")

    def login(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()
