def is_valid_amount(text: str) -> bool:
    try:
        val = float(text)
        return val > 0
    except:
        return False


def is_valid_channel(text: str) -> bool:
    return text.startswith("@") or text.startswith("-")
