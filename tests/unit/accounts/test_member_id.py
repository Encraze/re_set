"""The member id's format: `M-` and 8 characters of Crockford base32."""

import re

import pytest

from portal.accounts import member_id

FORMAT = re.compile(r"M-[0-9ABCDEFGHJKMNPQRSTVWXYZ]{8}")


def test_every_member_id_has_the_format() -> None:
    drawn = [member_id.new_member_id() for _ in range(2000)]

    assert all(FORMAT.fullmatch(one) for one in drawn)


def test_the_alphabet_is_the_digits_and_the_capitals_without_i_l_o_u() -> None:
    assert member_id.ALPHABET == "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def test_the_characters_are_drawn_with_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[str] = []

    def choose(alphabet: str) -> str:
        asked.append(alphabet)
        return "Z"

    monkeypatch.setattr("secrets.choice", choose)

    assert member_id.new_member_id() == "M-ZZZZZZZZ"
    assert asked == [member_id.ALPHABET] * 8
