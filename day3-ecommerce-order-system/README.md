
# ShopFlow - E-Commerce Order Management System

A modular Python-based e-commerce order management application
built using dataclasses, type hints, object-oriented programming,
and Streamlit.

## Features

- Product management and inventory tracking
- Dataclass-based data models
- Order creation and cart management
- Product quantity and stock validation
- Automatic subtotal and total calculation
- SAVE10 discount (10% off)
- FREESHIP discount (free shipping)
- Customer email validation
- Custom exception handling
- Strict static type checking with Mypy
- Automated tests with Pytest
- Interactive Streamlit dashboard

## Technology Stack

- Python
- Dataclasses
- Type Hints
- Streamlit
- Mypy
- Pytest
- Ruff

## Project Structure

```text
day3-ecommerce-order-system/
├── src/
│   ├── __init__.py
│   ├── models.py
│   ├── services.py
│   └── exceptions.py
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   └── test_services.py
├── ui/
│   └── app.py
├── .streamlit/
│   └── config.toml
├── main.py
├── pyproject.toml
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Clone the repository and enter the project directory.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run Backend Demo

```bash
python main.py
```

## Run Streamlit Application

```bash
python -m streamlit run ui/app.py
```

## Run Tests

```bash
python -m pytest -v
```

## Run Mypy

```bash
python -m mypy src main.py
```

## Run Ruff

```bash
python -m ruff check .
```

## Discount Rules

| Code | Discount |
|---|---|
| SAVE10 | 10% off product subtotal |
| FREESHIP | Removes shipping fee |

Default shipping fee: Rs. 200.

## Architecture

The application follows separation of concerns.

- models.py: Data structures and validation
- services.py: Business logic and checkout
- exceptions.py: Custom exceptions
- ui/app.py: Streamlit user interface
- tests/: Automated unit tests

## Limitations

This version uses Streamlit session state for temporary
data storage. A persistent database and production-grade
authentication are outside the current implementation.

## Author

Aleesha Nadeem
