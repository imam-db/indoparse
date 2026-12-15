"""The error raised in strict mode."""

from __future__ import annotations

from typing import Literal

Kind = Literal["number", "rupiah", "date", "phone", "nik"]


class IndoParseError(ValueError):
    """A value could not be read. Raised only when ``strict=True``.

    Attributes:
        value: the input as it was given.
        kind: what was being read: ``"number"``, ``"rupiah"``, ``"date"``, ``"phone"`` or ``"nik"``.
    """

    def __init__(self, value: object, kind: Kind) -> None:
        self.value = value
        self.kind: Kind = kind
        super().__init__(f"cannot read {value!r} as a {_NOUNS[kind]}")


_NOUNS: dict[str, str] = {
    "number": "number",
    "rupiah": "rupiah amount",
    "date": "date",
    "phone": "phone number",
    "nik": "NIK",
}


def is_blank(value: object) -> bool:
    """None, an empty string or only whitespace: missing data, not wrong data."""
    return value is None or (isinstance(value, str) and not value.strip())


def check_option(name: str, value: object, allowed: tuple[str, ...]) -> None:
    """Unknown options are a programming error, so they raise in both modes."""
    if value not in allowed:
        raise ValueError(f"invalid {name}: {value!r} (must be one of: {', '.join(allowed)})")
