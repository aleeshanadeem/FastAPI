
from typing import Any, NoReturn

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from src.exceptions import (
    EmptyOrderError,
    InsufficientStockError,
    ValidationError as DomainValidationError,
)
from src.models import Order, Product
from src.services import apply_discount, checkout, find_product


app = FastAPI(
    title="E-Commerce Order Management API",
    description=(
        "A REST API for managing products, inventory, orders, "
        "and discount codes."
    ),
    version="1.0.0",
)


# --------------------------------------------------
# In-memory storage
# Note: Data resets whenever the server restarts.
# --------------------------------------------------

products: list[Product] = [
    Product(
        id=1,
        name="Mechanical Keyboard",
        price=2500.0,
        stock=10,
    ),
    Product(
        id=2,
        name="Wireless Mouse",
        price=1500.0,
        stock=15,
    ),
    Product(
        id=3,
        name="USB-C Hub",
        price=3200.0,
        stock=8,
    ),
    Product(
        id=4,
        name="Laptop Stand",
        price=1800.0,
        stock=12,
    ),
    Product(
        id=5,
        name="Headphones",
        price=4500.0,
        stock=6,
    ),
]

orders: dict[str, Order] = {}
order_totals: dict[str, float] = {}

next_product_id = 6
next_order_id = 1


# --------------------------------------------------
# Request schemas
# --------------------------------------------------

class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    price: float = Field(ge=0, allow_inf_nan=False)
    stock: int = Field(ge=0)


class OrderItemRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer_email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    items: list[OrderItemRequest] = Field(min_length=1)
    discount_code: str = ""


class DiscountPreviewRequest(BaseModel):
    customer_email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )
    items: list[OrderItemRequest] = Field(min_length=1)
    discount_code: str = Field(min_length=1)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_product_or_404(product_id: int) -> Product:
    product = find_product(products, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} was not found.",
        )

    return product


def handle_business_error(error: Exception) -> NoReturn:
    if isinstance(error, InsufficientStockError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    if isinstance(error, EmptyOrderError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    if isinstance(error, DomainValidationError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="An unexpected error occurred.",
    )


def build_order(
    customer_email: str,
    items: list[OrderItemRequest],
) -> Order:
    global next_order_id

    order = Order(
        id=f"ORD-{next_order_id:04d}",
        customer_email=customer_email,
    )

    for requested_item in items:
        product = get_product_or_404(requested_item.product_id)
        order.add_item(
            product=product,
            quantity=requested_item.quantity,
        )

    return order


def order_response(order: Order) -> dict[str, Any]:
    subtotal = order.subtotal()
    final_total = order_totals[order.id]

    return {
        "order_id": order.id,
        "customer_email": order.customer_email,
        "items": [
            {
                "product_id": item.product.id,
                "product_name": item.product.name,
                "unit_price": item.product.price,
                "quantity": item.quantity,
                "subtotal": item.subtotal,
            }
            for item in order.items
        ],
        "subtotal": subtotal,
        "shipping_fee": order.SHIPPING_FEE,
        "final_total": final_total,
        "created_at": order.created_at.isoformat(),
    }


# --------------------------------------------------
# Basic endpoint
# --------------------------------------------------

@app.get("/", tags=["General"])
def home() -> dict[str, str]:
    return {
        "message": "Welcome to the E-Commerce Order Management API",
        "documentation": "/docs",
        "alternative_documentation": "/redoc",
    }


@app.get("/health", tags=["General"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


# --------------------------------------------------
# Product endpoints
# --------------------------------------------------

@app.get("/products", tags=["Products"])
def get_products() -> list[dict[str, Any]]:
    return [
        {
            "id": product.id,
            "name": product.name,
            "price": product.price,
            "stock": product.stock,
            "available": product.stock > 0,
        }
        for product in products
    ]


@app.get("/products/{product_id}", tags=["Products"])
def get_product(product_id: int) -> dict[str, Any]:
    product = get_product_or_404(product_id)

    return {
        "id": product.id,
        "name": product.name,
        "price": product.price,
        "stock": product.stock,
        "available": product.stock > 0,
    }


@app.post(
    "/products",
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
def create_product(data: ProductCreate) -> dict[str, Any]:
    global next_product_id

    try:
        product = Product(
            id=next_product_id,
            name=data.name,
            price=data.price,
            stock=data.stock,
        )

        products.append(product)
        next_product_id += 1

        return {
            "message": "Product created successfully.",
            "product": {
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "stock": product.stock,
            },
        }

    except DomainValidationError as error:
        handle_business_error(error)


# --------------------------------------------------
# Order endpoints
# --------------------------------------------------

@app.post(
    "/orders",
    status_code=status.HTTP_201_CREATED,
    tags=["Orders"],
)
def create_order(data: OrderCreate) -> dict[str, Any]:
    global next_order_id

    try:
        order = build_order(
            customer_email=data.customer_email,
            items=data.items,
        )

        final_amount = checkout(
            order=order,
            discount_code=data.discount_code,
        )

        orders[order.id] = order
        order_totals[order.id] = final_amount
        next_order_id += 1

        return {
            "message": "Order created successfully.",
            "order": order_response(order),
        }

    except (
        DomainValidationError,
        InsufficientStockError,
        EmptyOrderError,
    ) as error:
        handle_business_error(error)


@app.get("/orders", tags=["Orders"])
def get_orders() -> list[dict[str, Any]]:
    return [
        order_response(order)
        for order in orders.values()
    ]


@app.get("/orders/{order_id}", tags=["Orders"])
def get_order(order_id: str) -> dict[str, Any]:
    order = orders.get(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} was not found.",
        )

    return order_response(order)


# --------------------------------------------------
# Discount endpoint
# --------------------------------------------------

@app.post("/discount/preview", tags=["Discounts"])
def preview_discount(
    data: DiscountPreviewRequest,
) -> dict[str, Any]:
    try:
        preview_order = build_order(
            customer_email=data.customer_email,
            items=data.items,
        )

        final_amount = apply_discount(
            order=preview_order,
            code=data.discount_code,
        )

        return {
            "message": "Discount preview generated successfully.",
            "discount_code": data.discount_code.strip().upper(),
            "subtotal": preview_order.subtotal(),
            "shipping_fee": preview_order.SHIPPING_FEE,
            "final_amount": final_amount,
            "stock_deducted": False,
        }

    except (
        DomainValidationError,
        InsufficientStockError,
        EmptyOrderError,
    ) as error:
        handle_business_error(error)


# --------------------------------------------------
# Inventory endpoint
# --------------------------------------------------

@app.get("/inventory", tags=["Inventory"])
def get_inventory() -> dict[str, Any]:
    return {
        "total_products": len(products),
        "total_stock_units": sum(
            product.stock for product in products
        ),
        "products": [
            {
                "product_id": product.id,
                "product_name": product.name,
                "available_stock": product.stock,
            }
            for product in products
        ],
    }
