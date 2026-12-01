"""Inventory sorting, the cart badge, and the problem_user catalog."""

import pytest
from playwright.sync_api import Page, expect

from config import PASSWORD, PROBLEM_USER
from pages.catalog import BACKPACK_SLUG, BIKE_LIGHT_SLUG, FLEECE_NAME, ONESIE_NAME
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.inventory


def test_add_and_remove_items_updates_cart_badge(logged_in_inventory: InventoryPage) -> None:
    """Adding and removing products updates the header cart badge."""
    inventory = logged_in_inventory
    expect(inventory.cart_badge).to_have_count(0)

    inventory.add_item(BACKPACK_SLUG)
    expect(inventory.cart_badge).to_have_text("1")
    expect(inventory.by_test(f"remove-{BACKPACK_SLUG}")).to_be_visible()

    inventory.add_item(BIKE_LIGHT_SLUG)
    expect(inventory.cart_badge).to_have_text("2")

    inventory.remove_item(BACKPACK_SLUG)
    expect(inventory.cart_badge).to_have_text("1")

    inventory.remove_item(BIKE_LIGHT_SLUG)
    expect(inventory.cart_badge).to_have_count(0)
    expect(inventory.by_test(f"add-to-cart-{BIKE_LIGHT_SLUG}")).to_be_visible()


def test_sort_by_price_low_to_high(logged_in_inventory: InventoryPage) -> None:
    """Price (low to high) orders the catalog from the onesie to the fleece."""
    inventory = logged_in_inventory
    inventory.sort_by_price_low_to_high()

    expect(inventory.active_sort).to_have_text("Price (low to high)")
    expect(inventory.item_names.first).to_have_text(ONESIE_NAME)
    expect(inventory.item_names.last).to_have_text(FLEECE_NAME)

    amounts = inventory.price_amounts()
    assert amounts == sorted(amounts)
    assert amounts[0] < amounts[-1]


def test_problem_user_catalog_images_are_broken(page: Page, login_page: LoginPage) -> None:
    """problem_user can sign in, and every catalog image is the broken-image asset."""
    login_page.open()
    login_page.login(PROBLEM_USER, PASSWORD)

    inventory = InventoryPage(page)
    expect(inventory.title).to_have_text("Products")
    expect(inventory.item_images.first).to_be_visible()

    sources = inventory.item_images.evaluate_all(
        "elements => elements.map((element) => element.getAttribute('src'))"
    )
    assert sources
    assert len(sources) == inventory.item_names.count()
    assert len(set(sources)) == 1
    assert sources[0] is not None
    assert "sl-404" in sources[0]
