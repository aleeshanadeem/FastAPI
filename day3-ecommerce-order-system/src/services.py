from src.exceptions import EmptyOrderError, ValidationError
from src.models import Order, Product

# ==========================================
# PRODUCT SEARCH
# ==========================================


def find_product(
    products: list[Product],
    product_id: int,
) -> Product | None:
    """
    Find a product using its ID.

    Returns:
        Product: If the product exists.
        None: If the product is not found.
    """

    for product in products:
        if product.id == product_id:
            return product

    return None


# ==========================================
# DISCOUNT MANAGEMENT
# ==========================================


def apply_discount(
    order: Order,
    code: str,
) -> float:
    """
    Apply a discount code and calculate the final payable amount.

    SAVE10:
        Gives 10% discount on product subtotal.

    FREESHIP:
        Removes the shipping fee.

    Empty code:
        Applies no discount.
    """

    normalized_code = code.strip().upper()

    if not order.items:
        raise EmptyOrderError("Cannot apply discount to an empty order.")

    subtotal = order.subtotal()
    shipping = order.SHIPPING_FEE

    if normalized_code == "SAVE10":
        discount = subtotal * 0.10

        final_amount = subtotal - discount + shipping

    elif normalized_code == "FREESHIP":
        final_amount = subtotal

    elif normalized_code == "":
        final_amount = order.total()

    else:
        raise ValidationError(f"Invalid discount code: {normalized_code}")

    return round(final_amount, 2)


# ==========================================
# CHECKOUT MANAGEMENT
# ==========================================


def checkout(
    order: Order,
    discount_code: str = "",
) -> float:
    """
    Validate an order, calculate the final amount,
    and deduct product stock after successful validation.

    Stock is deducted only after all checks succeed.
    """

    if not order.items:
        raise EmptyOrderError("Cannot checkout an empty order.")

    # Step 1: Aggregate quantities for duplicate products.
    requested_quantities: dict[int, int] = {}

    for item in order.items:
        product_id = item.product.id

        requested_quantities[product_id] = (
            requested_quantities.get(product_id, 0) + item.quantity
        )

    # Step 2: Validate stock before making changes.
    for product_id, requested_qty in requested_quantities.items():
        product = find_product(
            [item.product for item in order.items],
            product_id,
        )

        if product is None:
            raise ValidationError(f"Product ID {product_id} was not found.")

        if not product.is_available(requested_qty):
            raise ValidationError(
                f"Insufficient stock for {product.name}. "
                f"Available: {product.stock}, "
                f"Requested: {requested_qty}."
            )

    # Step 3: Calculate final amount.
    final_amount = apply_discount(
        order,
        discount_code,
    )

    # Step 4: Deduct stock after successful validation.
    for product_id, requested_qty in requested_quantities.items():
        product = find_product(
            [item.product for item in order.items],
            product_id,
        )

        if product is not None:
            product.stock -= requested_qty

    return final_amount
