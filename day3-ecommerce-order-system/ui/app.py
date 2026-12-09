import streamlit as st
import pandas as pd

from src.models import Product, Order
from src.services import checkout, find_product
from src.exceptions import ECommerceError

st.set_page_config(
    page_title="ShopFlow | Order Management",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Session State
# -----------------------------

if "products" not in st.session_state:
    st.session_state.products = [
        Product(1, "Mechanical Keyboard", 2500.0, 10),
        Product(2, "Wireless Mouse", 1500.0, 15),
        Product(3, "USB-C Hub", 3200.0, 8),
        Product(4, "Laptop Stand", 1800.0, 12),
        Product(5, "Headphones", 4500.0, 6),
    ]

if "orders" not in st.session_state:
    st.session_state.orders = []

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "next_product_id" not in st.session_state:
    st.session_state.next_product_id = 6

if "next_order_id" not in st.session_state:
    st.session_state.next_order_id = 1

products: list[Product] = st.session_state.products

# -----------------------------
# Helper Functions
# -----------------------------

def money(amount: float) -> str:
    return f"Rs. {amount:,.2f}"

def clear_cart() -> None:
    st.session_state.cart = {}

# -----------------------------
# Sidebar Navigation
# -----------------------------

st.sidebar.title("🛍️ ShopFlow")
st.sidebar.caption("E-Commerce Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Products",
        "Create Order",
        "Order History",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Built with Python & Streamlit")

# -----------------------------
# Dashboard
# -----------------------------

if page == "Dashboard":
    st.title("Dashboard")
    st.caption("Your store overview at a glance.")

    total_products = len(products)
    total_orders = len(st.session_state.orders)
    total_stock = sum(product.stock for product in products)

    # FIX: Changed order["total"] to order["Total"]
    revenue = sum(
        order["Total"]
        for order in st.session_state.orders
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Products", total_products)
    col2.metric("Orders", total_orders)
    col3.metric("Inventory Units", total_stock)
    col4.metric("Revenue", money(revenue))

    st.divider()
    st.subheader("Inventory Overview")

    inventory_data = [
        {
            "Product": product.name,
            "Price": product.price,
            "Stock": product.stock,
            "Availability": (
                "In Stock" if product.stock > 0 else "Out of Stock"
            ),
        }
        for product in products
    ]

    st.dataframe(
        pd.DataFrame(inventory_data),
        width="stretch", # FIX: Changed use_container_width to width
        hide_index=True,
    )

    st.subheader("Recent Orders")

    if st.session_state.orders:
        st.dataframe(
            pd.DataFrame(st.session_state.orders[-5:]),
            width="stretch", # FIX
            hide_index=True,
        )
    else:
        st.info("No orders have been created yet.")


# -----------------------------
# Product Management
# -----------------------------

elif page == "Products":
    st.title("Product Management")
    st.caption("Manage your store inventory.")

    with st.expander("➕ Add New Product", expanded=False):
        with st.form("add_product_form"):
            name = st.text_input("Product Name")
            price = st.number_input(
                "Price (Rs.)",
                min_value=0.0,
                step=100.0,
            )
            stock = st.number_input(
                "Available Stock",
                min_value=0,
                step=1,
            )

            submitted = st.form_submit_button(
                "Add Product",
                width="stretch", # FIX
            )

            if submitted:
                if not name.strip():
                    st.error("Product name cannot be empty.")
                else:
                    try:
                        product = Product(
                            id=st.session_state.next_product_id,
                            name=name.strip(),
                            price=float(price),
                            stock=int(stock),
                        )

                        st.session_state.products.append(product)
                        st.session_state.next_product_id += 1

                        st.success("Product added successfully!")
                        st.rerun()

                    except ECommerceError as error:
                        st.error(str(error))

    st.divider()
    st.subheader("Available Products")

    for product in products:
        col1, col2, col3, col4 = st.columns([3, 2, 2, 2])

        col1.write(f"**{product.name}**")
        col2.write(money(product.price))
        col3.write(f"Stock: {product.stock}")

        if product.stock > 0:
            col4.success("In Stock")
        else:
            col4.error("Out of Stock")


# -----------------------------
# Create Order
# -----------------------------

elif page == "Create Order":
    st.title("Create New Order")
    st.caption("Select products and prepare customer checkout.")

    with st.form("customer_form"):
        customer_email = st.text_input(
            "Customer Email",
            placeholder="customer@example.com",
        )

        customer_submitted = st.form_submit_button(
            "Save Customer Details"
        )

        if customer_submitted:
            if "@" not in customer_email or "." not in customer_email:
                st.error("Please enter a valid email.")
            else:
                st.session_state.customer_email = customer_email.strip()
                st.success("Customer details saved!")

    email = st.session_state.get("customer_email", "")

    if email:
        st.divider()
        st.subheader("Select Products")

        available_products = [
            product for product in products
            if product.stock > 0
        ]

        if available_products:
            selected_product_id = st.selectbox(
                "Choose Product",
                options=[p.id for p in available_products],
                format_func=lambda product_id: next(
                    p.name
                    for p in available_products
                    if p.id == product_id
                ),
            )

            selected_product = find_product(
                products,
                selected_product_id,
            )

            if selected_product is not None:
                st.write(
                    f"Price: **{money(selected_product.price)}**"
                )

                quantity = st.number_input(
                    "Quantity",
                    min_value=1,
                    max_value=selected_product.stock,
                    value=1,
                    step=1,
                )

                if st.button("Add to Cart", width="stretch"): # FIX
                    existing = st.session_state.cart.get(
                        selected_product.id, 0
                    )

                    if existing + quantity > selected_product.stock:
                        st.error("Requested quantity exceeds stock.")
                    else:
                        st.session_state.cart[selected_product.id] = (
                            existing + quantity
                        )
                        st.success("Product added to cart!")
                        st.rerun()

        else:
            st.warning("No products currently available.")

        st.divider()
        st.subheader("Shopping Cart")

        cart_items = []

        for product_id, qty in st.session_state.cart.items():
            product = find_product(products, product_id)

            if product is not None:
                cart_items.append({
                    "Product": product.name,
                    "Quantity": qty,
                    "Price": product.price,
                    "Subtotal": product.price * qty,
                })

        if cart_items:
            st.dataframe(
                pd.DataFrame(cart_items),
                width="stretch", # FIX
                hide_index=True,
            )

            subtotal = sum(
                item["Subtotal"] for item in cart_items
            )

            shipping = 200.0

            st.write(f"Subtotal: **{money(subtotal)}**")
            st.write(f"Shipping: **{money(shipping)}**")

            discount_code = st.text_input(
                "Discount Code",
                placeholder="SAVE10 or FREESHIP",
            )

            normalized_code = discount_code.strip().upper()

            if normalized_code == "SAVE10":
                preview = subtotal * 0.90 + shipping
            elif normalized_code == "FREESHIP":
                preview = subtotal
            else:
                preview = subtotal + shipping

            st.metric("Estimated Total", money(preview))

            if st.button(
                "Complete Checkout",
                type="primary",
                width="stretch", # FIX
            ):
                order = Order(
                    id=f"ORD-{st.session_state.next_order_id:04d}",
                    customer_email=email,
                )

                try:
                    for product_id, qty in st.session_state.cart.items():
                        product = find_product(products, product_id)

                        if product is not None:
                            order.add_item(product, qty)

                    final_amount = checkout(order, discount_code)

                    st.session_state.orders.append({
                        "Order ID": order.id,
                        "Customer": order.customer_email,
                        "Items": len(order.items),
                        "Total": final_amount, # Capital T used here
                        "Created At": order.created_at.strftime(
                            "%Y-%m-%d %H:%M"
                        ),
                    })

                    st.session_state.next_order_id += 1

                    clear_cart()
                    st.session_state.customer_email = ""

                    st.success(
                        f"Order completed! Total: {money(final_amount)}"
                    )

                    st.balloons()

                except ECommerceError as error:
                    st.error(str(error))

                except ValueError as error:
                    st.error(str(error))

        else:
            st.info("Your shopping cart is empty.")

    else:
        st.info("Please save customer details to start an order.")


# -----------------------------
# Order History
# -----------------------------

elif page == "Order History":
    st.title("Order History")
    st.caption("View previously completed orders.")

    orders = st.session_state.orders

    if orders:
        st.dataframe(
            pd.DataFrame(orders),
            width="stretch", # FIX
            hide_index=True,
        )

        total_revenue = sum(
            order["Total"] for order in orders
        )

        st.metric(
            "Total Revenue",
            money(total_revenue),
        )

    else:
        st.info("No orders found.")