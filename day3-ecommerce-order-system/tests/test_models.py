import pytest

from src.exceptions import (
    InsufficientStockError,
    ValidationError,
)
from src.models import Order, OrderItem, Product


def test_product_creation() -> None:
    product = Product(1, "Keyboard", 2500.0, 10)

    assert product.name == "Keyboard"
    assert product.price == 2500.0
    assert product.stock == 10


def test_negative_price_rejected() -> None:
    with pytest.raises(ValidationError):
        Product(1, "Keyboard", -100.0, 10)


def test_negative_stock_rejected() -> None:
    with pytest.raises(ValidationError):
        Product(1, "Keyboard", 100.0, -5)


def test_product_availability() -> None:
    product = Product(1, "Mouse", 1500.0, 5)

    assert product.is_available(3) is True
    assert product.is_available(6) is False
    assert product.is_available(0) is False


def test_zero_quantity_rejected() -> None:
    product = Product(1, "Mouse", 1500.0, 5)

    with pytest.raises(ValidationError):
        OrderItem(product, 0)


def test_insufficient_stock_rejected() -> None:
    product = Product(1, "Mouse", 1500.0, 5)

    with pytest.raises(InsufficientStockError):
        OrderItem(product, 10)


def test_order_add_item() -> None:
    product = Product(1, "Mouse", 1500.0, 10)
    order = Order("ORD-001", "test@example.com")

    order.add_item(product, 2)

    assert len(order.items) == 1
    assert order.items[0].quantity == 2


def test_duplicate_product_merges_quantity() -> None:
    product = Product(1, "Mouse", 1500.0, 10)
    order = Order("ORD-001", "test@example.com")

    order.add_item(product, 2)
    order.add_item(product, 3)

    assert len(order.items) == 1
    assert order.items[0].quantity == 5


def test_duplicate_quantity_cannot_exceed_stock() -> None:
    product = Product(1, "Mouse", 1500.0, 5)
    order = Order("ORD-001", "test@example.com")

    order.add_item(product, 3)

    with pytest.raises(InsufficientStockError):
        order.add_item(product, 3)


def test_invalid_email_rejected() -> None:
    with pytest.raises(ValidationError):
        Order("ORD-001", "invalid-email")
