ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BASE = len(ALPHABET)  

import hashlib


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


def generate_hash_code(url: str, salt: str = "", length: int = 7) -> str:
    """
    Generate a short code by hashing the URL (+ an optional salt used to
    resolve collisions) with MD5, then Base62-encoding a slice of the digest.

    Why hashing instead of just encoding the DB id:
    - The same input always produces the same hash, so identical URLs can be
      detected/reused if desired.
    - It doesn't leak how many URLs have been shortened so far (an
      auto-increment id does - e.g. short_code "5" tells you you're the 5th user).
    - It mirrors how real-world systems (bit.ly-style) generate codes, which is
      exactly what interviewers expect to hear about.

    Collision handling: if the generated code already exists for a DIFFERENT
    url, the caller re-invokes this with a different `salt` (e.g. a retry
    counter) to deterministically produce a different code.
    """
    digest = hashlib.md5(f"{url}{salt}".encode()).hexdigest()
    num = int(digest, 16)
    code = encode_base62(num)
    return code[:length]
