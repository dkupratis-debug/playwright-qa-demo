"""Checkout completion and customer-information validation."""

import re

import pytest
from playwright.sync_api import Page, expect

from pages.cart_page import CartPage
from pages.catalog import (
    BACKPACK_SLUG,
    ONESIE_ITEM_TOTAL,
    ONESIE_NAME,
    ONESIE_SLUG,
)
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage

pytestmark = pytest.mark.checkout

THANK_YOU = "Thank you for your order!"
ORDER_DISPATCHED = (
    "Your order has been dispatched, and will arrive just as fast as the pony can get there!"
)
FIRST_NAME_REQUIRED = "Error: First Name is required"
POSTAL_CODE_REQUIRED = "Error: Postal Code is required"


def _start_checkout(inventory: InventoryPage, slug: str) -> CheckoutPage:
    inventory.add_item(slug)
    inventory.open_cart()
    cart = CartPage(inventory.page)
    expect(cart.title).to_have_text("Your Cart")
    cart.checkout()
    checkout = CheckoutPage(inventory.page)
    expect(checkout.title).to_have_text("Checkout: Your Information")
    return checkout


@pytest.mark.smoke
def test_checkout_completes_with_thank_you(page: Page, logged_in_inventory: InventoryPage) -> None:
    """A filled-in checkout finishes on the thank-you page."""
    checkout = _start_checkout(logged_in_inventory, ONESIE_SLUG)
    checkout.fill_information(first_name="Jordan", last_name="Lee", postal_code="12345")
    checkout.continue_checkout()

    expect(checkout.title).to_have_text("Checkout: Overview")
    expect(checkout.item_names).to_have_text(ONESIE_NAME)
    expect(checkout.subtotal).to_have_text(ONESIE_ITEM_TOTAL)

    checkout.finish()

    expect(page).to_have_url(re.compile(r"/checkout-complete\.html$"))
    expect(checkout.title).to_have_text("Checkout: Complete!")
    expect(checkout.complete_header).to_have_text(THANK_YOU)
    expect(checkout.complete_text).to_have_text(ORDER_DISPATCHED)


def test_checkout_requires_first_name(page: Page, logged_in_inventory: InventoryPage) -> None:
    """Continuing without a first name stays on the information step and shows an error."""
    checkout = _start_checkout(logged_in_inventory, BACKPACK_SLUG)
    checkout.fill_information(last_name="Lee", postal_code="12345")
    checkout.continue_checkout()

    expect(checkout.error).to_have_text(FIRST_NAME_REQUIRED)
    expect(checkout.title).to_have_text("Checkout: Your Information")
    expect(page).to_have_url(re.compile(r"/checkout-step-one\.html$"))


def test_checkout_requires_postal_code(page: Page, logged_in_inventory: InventoryPage) -> None:
    """Continuing without a postal code stays on the information step and shows an error."""
    checkout = _start_checkout(logged_in_inventory, BACKPACK_SLUG)
    checkout.fill_information(first_name="Jordan", last_name="Lee")
    checkout.continue_checkout()

    expect(checkout.error).to_have_text(POSTAL_CODE_REQUIRED)
    expect(checkout.title).to_have_text("Checkout: Your Information")
    expect(page).to_have_url(re.compile(r"/checkout-step-one\.html$"))
