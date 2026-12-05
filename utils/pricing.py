"""Independent calculation of the expected amounts, used as the test oracle."""
from utils.catalog import is_eco

ECO_DISCOUNT = 0.05


def subtotal(lines: list[tuple[dict, int]]) -> float:
    return sum(product["price"] * quantity for product, quantity in lines)


def total(lines: list[tuple[dict, int]]) -> float:
    """5% eco discount applies when more than half of the units are rated A or B."""
    units = sum(quantity for _, quantity in lines)
    eco_units = sum(quantity for product, quantity in lines if is_eco(product))
    discount = ECO_DISCOUNT if eco_units / units > 0.5 else 0
    return subtotal(lines) * (1 - discount)
