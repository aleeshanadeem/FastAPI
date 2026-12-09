from src.models import Order, Product
from src.services import apply_discount, checkout


def main() -> None:
    keyboard = Product(
        id=1,
        name="Mechanical Keyboard",
        price=2500.0,
        stock=10,
    )

    mouse = Product(
        id=2,
        name="Wireless Mouse",
        price=1500.0,
        stock=15,
    )

    order = Order(
        id="ORD-001",
        customer_email="customer@example.com",
    )

    order.add_item(keyboard, 2)
    order.add_item(mouse, 1)

    print("=" * 45)
    print("       SHOPFLOW ORDER MANAGEMENT")
    print("=" * 45)

    print(f"Order ID: {order.id}")
    print(f"Customer: {order.customer_email}")

    for item in order.items:
        print(f"{item.product.name} x {item.quantity} = Rs. {item.subtotal:.2f}")

    print("-" * 45)
    print(f"Subtotal: Rs. {order.subtotal():.2f}")
    print(f"Shipping: Rs. {order.SHIPPING_FEE:.2f}")
    print(f"Normal Total: Rs. {order.total():.2f}")

    print("\nDiscount Preview:")
    print(
        "SAVE10:",
        f"Rs. {apply_discount(order, 'SAVE10'):.2f}",
    )
    print(
        "FREESHIP:",
        f"Rs. {apply_discount(order, 'FREESHIP'):.2f}",
    )

    final_amount = checkout(order, "SAVE10")

    print("\nCheckout Successful!")
    print(f"Final Amount: Rs. {final_amount:.2f}")
    print(f"Keyboard Stock Remaining: {keyboard.stock}")
    print(f"Mouse Stock Remaining: {mouse.stock}")


if __name__ == "__main__":
    main()
