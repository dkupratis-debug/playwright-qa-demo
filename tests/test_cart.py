"""Shopping cart contents."""

import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.catalog import (
    BACKPACK_NAME,
    BACKPACK_PRICE,
    BACKPACK_SLUG,
    BIKE_LIGHT_NAME,
    BIKE_LIGHT_PRICE,
    BIKE_LIGHT_SLUG,
    ONESIE_NAME,
    ONESIE_SLUG,
)
from pages.inventory_page import InventoryPage

pytestmark = pytest.mark.cart


def test_cart_lists_added_items(logged_in_inventory: InventoryPage) -> None:
    """Items added from the inventory show their name, price, and quantity in the cart."""
    inventory = logged_in_inventory
    inventory.add_item(BACKPACK_SLUG)
    inventory.add_item(BIKE_LIGHT_SLUG)
    inventory.open_cart()

    cart = CartPage(inventory.page)
    expect(cart.title).to_have_text("Your Cart")
    expect(cart.items).to_have_count(2)

    backpack = cart.item_named(BACKPACK_NAME)
    bike_light = cart.item_named(BIKE_LIGHT_NAME)
    expect(backpack.locator("[data-test='inventory-item-price']")).to_have_text(BACKPACK_PRICE)
    expect(bike_light.locator("[data-test='inventory-item-price']")).to_have_text(BIKE_LIGHT_PRICE)
    expect(backpack.locator("[data-test='item-quantity']")).to_have_text("1")
    expect(bike_light.locator("[data-test='item-quantity']")).to_have_text("1")
    expect(cart.cart_badge).to_have_text("2")


def test_removing_item_from_cart_updates_contents(logged_in_inventory: InventoryPage) -> None:
    """Removing a line from the cart drops that item and decrements the badge."""
    inventory = logged_in_inventory
    inventory.add_item(BACKPACK_SLUG)
    inventory.add_item(ONESIE_SLUG)
    inventory.open_cart()

    cart = CartPage(inventory.page)
    cart.remove_item(ONESIE_SLUG)

    expect(cart.item_named(ONESIE_NAME)).to_have_count(0)
    expect(cart.item_named(BACKPACK_NAME)).to_be_visible()
    expect(cart.items).to_have_count(1)
    expect(cart.cart_badge).to_have_text("1")
