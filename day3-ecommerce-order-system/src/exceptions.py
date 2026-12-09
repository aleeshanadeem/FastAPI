class ECommerceError(Exception):
    """Base exception for the e-commerce application."""


class ValidationError(ECommerceError):
    """Raised when supplied data is invalid."""


class InsufficientStockError(ECommerceError):
    """Raised when requested quantity exceeds available stock."""


class EmptyOrderError(ECommerceError):
    """Raised when checkout is attempted with an empty order."""
