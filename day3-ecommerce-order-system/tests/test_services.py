import pytest

from src.exceptions import EmptyOrderError, ValidationError
from src.models import Order, Product
from src.services import apply_discount, checkout, find_product


def create_sample_order() -> Order:
    keyboard = Product(1, "Keyboard", 2500.0, 10)
    mouse = Product(2, "Mouse", 1500.0, 10)

    order = Order("ORD-001", "test@example.com")
    order.add_item(keyboard, 2)
    order.add_item(mouse, 1)

    return order


def test_save10_discount() -> None:
    order = create_sample_order()

    assert apply_discount(order, "SAVE10") == 6050.0


def test_freeship_discount() -> None:
    order = create_sample_order()

    assert apply_discount(order, "FREESHIP") == 6500.0


def test_empty_discount_code() -> None:
    order = create_sample_order()

    assert apply_discount(order, "") == 6700.0


def test_discount_is_case_insensitive() -> None:
    order = create_sample_order()

    assert apply_discount(order, "save10") == 6050.0


def test_invalid_discount_code() -> None:
    order = create_sample_order()

    with pytest.raises(ValidationError):
        apply_discount(order, "INVALID")


def test_empty_order_discount_rejected() -> None:
    order = Order("ORD-002", "test@example.com")

    with pytest.raises(EmptyOrderError):
        apply_discount(order, "SAVE10")


def test_successful_checkout_deducts_stock() -> None:
    order = create_sample_order()

    final_amount = checkout(order, "SAVE10")

    assert final_amount == 6050.0
    assert order.items[0].product.stock == 8
    assert order.items[1].product.stock == 9


def test_failed_checkout_does_not_deduct_stock() -> None:
    product = Product(1, "Keyboard", 2500.0, 2)

    order = Order("ORD-003", "test@example.com")
    order.add_item(product, 2)

    # Simulate another transaction consuming the stock.
    product.stock = 1

    with pytest.raises(ValidationError):
        checkout(order)

    assert product.stock == 1


def test_find_product() -> None:
    products = [
        Product(1, "Keyboard", 2500.0, 10),
        Product(2, "Mouse", 1500.0, 10),
    ]

    result = find_product(products, 1)

    assert result is not None
    assert result.name == "Keyboard"


def test_find_missing_product() -> None:
    products = [Product(1, "Keyboard", 2500.0, 10)]

    assert find_product(products, 99) is None
