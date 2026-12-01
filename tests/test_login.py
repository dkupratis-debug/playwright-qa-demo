"""Authentication behavior for the published demo accounts."""

import re

import pytest
from playwright.sync_api import Page, expect

from config import LOCKED_OUT_USER, PASSWORD, STANDARD_USER
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.login

LOCKED_OUT_ERROR = "Epic sadface: Sorry, this user has been locked out."
INVALID_PASSWORD_ERROR = "Epic sadface: Username and password do not match any user in this service"


@pytest.mark.smoke
def test_standard_user_can_log_in(page: Page, login_page: LoginPage) -> None:
    """standard_user with the published password lands on the inventory."""
    login_page.open()
    login_page.login(STANDARD_USER, PASSWORD)

    inventory = InventoryPage(page)
    expect(inventory.title).to_have_text("Products")
    expect(inventory.inventory_list).to_be_visible()
    expect(page).to_have_url(re.compile(r"/inventory\.html$"))


def test_locked_out_user_sees_error(page: Page, login_page: LoginPage) -> None:
    """locked_out_user is rejected with the lockout message and stays on login."""
    login_page.open()
    login_page.login(LOCKED_OUT_USER, PASSWORD)

    expect(login_page.error).to_have_text(LOCKED_OUT_ERROR)
    expect(login_page.login_button).to_be_visible()
    expect(page).not_to_have_url(re.compile(r"/inventory\.html$"))


def test_invalid_password_shows_error(login_page: LoginPage) -> None:
    """A real demo username with the wrong password shows the credentials error."""
    login_page.open()
    login_page.login(STANDARD_USER, "wrong-password")

    expect(login_page.error).to_have_text(INVALID_PASSWORD_ERROR)
    expect(login_page.login_button).to_be_visible()


def test_logout_returns_to_login(page: Page, logged_in_inventory: InventoryPage) -> None:
    """The header menu logout link returns to the login form."""
    logged_in_inventory.logout()

    expect(page.locator("[data-test='username']")).to_be_visible()
    expect(page.locator("[data-test='login-button']")).to_be_visible()
    expect(page.locator("[data-test='inventory-container']")).to_have_count(0)
