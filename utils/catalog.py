"""Selection of products read from the API at runtime."""

ECO_RATINGS = {"A", "B"}


def is_purchasable(product: dict) -> bool:
    """In stock, normally priced, and without a per-cart purchase limit."""
    return (
        product["in_stock"]
        and not product["is_location_offer"]
        and not product["is_rental"]
        and "only one" not in product["description"].lower()
    )


def is_eco(product: dict) -> bool:
    return product.get("co2_rating") in ECO_RATINGS


def search_term(product: dict) -> str:
    """The longest plain word of a product name."""
    words = [word for word in product["name"].split() if word.isalpha()]
    return max(words, key=len)
