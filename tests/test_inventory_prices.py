"""Exercise displayed-price parsing without starting a browser."""

from unittest.mock import Mock

import pytest

from pages.inventory_page import InventoryPage


def inventory_with_prices(prices: list[str]) -> InventoryPage:
    inventory = object.__new__(InventoryPage)
    inventory.item_prices = Mock()
    inventory.item_prices.all_inner_texts.return_value = prices
    return inventory


@pytest.mark.parametrize(
    "invalid",
    ["$NaN", "$nan", "$Infinity", "$+inf", "$-Infinity", "$-inf", "$1e309", "$-1e309"],
)
def test_nonfinite_displayed_price_is_rejected(invalid: str) -> None:
    inventory = inventory_with_prices(["$7.99", invalid, "$49.99"])

    with pytest.raises(ValueError, match="Inventory prices must be finite"):
        inventory.price_amounts()


@pytest.mark.parametrize(
    ("prices", "expected"),
    [
        (["$7.99", "$9.99", "$15.99", "$15.99", "$29.99", "$49.99"],
         [7.99, 9.99, 15.99, 15.99, 29.99, 49.99]),
        (["0", "$0.00", "$-0.01", "$+2.5", "1e2"], [0.0, 0.0, -0.01, 2.5, 100.0]),
    ],
)
def test_existing_finite_parsing_is_preserved(prices: list[str], expected: list[float]) -> None:
    assert inventory_with_prices(prices).price_amounts() == expected


def test_finite_out_of_order_prices_are_not_silently_sorted() -> None:
    amounts = inventory_with_prices(["$7.99", "$29.99", "$9.99", "$49.99"]).price_amounts()

    assert amounts == [7.99, 29.99, 9.99, 49.99]
    assert amounts != sorted(amounts)


def test_ordinary_invalid_numeric_text_remains_an_error() -> None:
    with pytest.raises(ValueError):
        inventory_with_prices(["$7.99", "$broken", "$49.99"]).price_amounts()
