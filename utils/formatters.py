def format_amount(amount: float) -> str:
    return f"{amount:,.0f}"


def format_offer_type(offer_type: str) -> str:
    return "فروش" if offer_type == "sell" else "خرید"
