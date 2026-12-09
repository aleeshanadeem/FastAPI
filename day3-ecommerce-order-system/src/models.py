import re
from dataclasses import dataclass, field
from datetime import datetime
from math import isfinite

from src.exceptions import (
    InsufficientStockError,
    ValidationError,
)


@dataclass
class Product:
    id: int
    name: str
    price: float
    stock: int

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValidationError("Product ID must be positive.")

        if not self.name.strip():
            raise ValidationError("Product name cannot be empty.")

        if not isfinite(self.price) or self.price < 0:
            raise ValidationError("Price must be a finite, non-negative number.")

        if self.stock < 0:
            raise ValidationError("Stock cannot be negative.")

    def is_available(self, qty: int) -> bool:
        if qty <= 0:
            return False

        return self.stock >= qty


@dataclass(frozen=True)
class OrderItem:
    product: Product
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValidationError("Quantity must be greater than zero.")

        if not self.product.is_available(self.quantity):
            raise InsufficientStockError(
                f"Only {self.product.stock} units of {self.product.name} are available."
            )

    @property
    def subtotal(self) -> float:
        return round(self.product.price * self.quantity, 2)


@dataclass
class Order:
    id: str
    customer_email: str
    items: list[OrderItem] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    SHIPPING_FEE: float = field(default=200.0, init=False, repr=False)

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValidationError("Order ID cannot be empty.")

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(email_pattern, self.customer_email):
            raise ValidationError("Please provide a valid email address.")

    def add_item(self, product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise ValidationError("Quantity must be greater than zero.")

        existing_quantity = sum(
            item.quantity for item in self.items if item.product.id == product.id
        )

        total_quantity = existing_quantity + quantity

        if not product.is_available(total_quantity):
            raise InsufficientStockError(
                f"Requested {total_quantity} units of "
                f"{product.name}, but only {product.stock} are available."
            )

        # Keep the same product reference for duplicate product IDs.
        if any(item.product.id == product.id for item in self.items):
            existing_product = next(
                item.product for item in self.items if item.product.id == product.id
            )

            if existing_product is not product:
                raise ValidationError(
                    "Different product objects have the same product ID."
                )

        self.items = [item for item in self.items if item.product.id != product.id]

        self.items.append(OrderItem(product=product, quantity=total_quantity))

    def subtotal(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    def total(self) -> float:
        return round(self.subtotal() + self.SHIPPING_FEE, 2)
