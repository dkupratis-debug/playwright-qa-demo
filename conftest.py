"""Suite configuration: base URL, browser defaults, and failure artifacts.

The base URL is https://www.saucedemo.com unless ``--base-url`` or the
``BASE_URL`` environment variable overrides it.

On failure, pytest-playwright keeps a full-page screenshot and a trace under
``test-results/``. Passing tests do not leave those artifacts behind.
"""

import os
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from config import DEFAULT_BASE_URL, PASSWORD, STANDARD_USER
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def pytest_configure(config: pytest.Config) -> None:
    (config.rootpath / "reports").mkdir(exist_ok=True)
    (config.rootpath / "test-results").mkdir(exist_ok=True)

    env_url = os.environ.get("BASE_URL")
    if env_url:
        config.option.base_url = env_url
    elif not config.getoption("base_url"):
        config.option.base_url = config.getini("base_url") or DEFAULT_BASE_URL

    # Plugin defaults are "off". Turn failure artifacts on unless a flag
    # already selected another mode (for example via pytest.ini addopts).
    if config.getoption("tracing") == "off":
        config.option.tracing = "retain-on-failure"
    if config.getoption("screenshot") == "off":
        config.option.screenshot = "only-on-failure"
    if not config.getoption("full_page_screenshot"):
        config.option.full_page_screenshot = True


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any], base_url: str) -> dict[str, Any]:
    return {
        **browser_context_args,
        "base_url": base_url,
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    return {
        **browser_type_launch_args,
        "args": ["--disable-dev-shm-usage"],
    }


@pytest.fixture(scope="session", autouse=True)
def _expect_timeout() -> None:
    expect.set_options(timeout=15_000)


@pytest.fixture(autouse=True)
def _page_timeouts(page: Page) -> None:
    page.set_default_timeout(20_000)
    page.set_default_navigation_timeout(45_000)


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def logged_in_inventory(page: Page) -> InventoryPage:
    """Product inventory for a new standard_user session."""
    login = LoginPage(page)
    login.open()
    login.login(STANDARD_USER, PASSWORD)
    inventory = InventoryPage(page)
    expect(inventory.title).to_have_text("Products")
    return inventory
