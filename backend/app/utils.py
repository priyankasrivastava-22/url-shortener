ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BASE = len(ALPHABET)  # 62


def encode_base62(num: int) -> str:
    """Convert a positive integer (the DB row id) into a Base62 short code."""
    if num == 0:
        return ALPHABET[0]

    chars = []
    while num > 0:
        num, remainder = divmod(num, BASE)
        chars.append(ALPHABET[remainder])

    return "".join(reversed(chars))


def decode_base62(short_code: str) -> int:
    """Reverse of encode_base62 - turns a short code back into the row id."""
    num = 0
    for char in short_code:
        num = num * BASE + ALPHABET.index(char)
    return num
