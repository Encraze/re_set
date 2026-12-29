"""The member id other members know a member by, derived from nothing the account holds."""

import secrets

# Crockford base32: the digits and the capitals without I, L, O and U.
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
LENGTH = 8


def new_member_id() -> str:
    """Draw a member id: `M-` and 8 random characters of the alphabet."""
    return "M-" + "".join(secrets.choice(ALPHABET) for _ in range(LENGTH))
