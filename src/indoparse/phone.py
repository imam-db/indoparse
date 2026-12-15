"""Indonesian mobile numbers in one format."""

from __future__ import annotations

import math
import re
from typing import Literal

from ._errors import IndoParseError, check_option, is_blank

PhoneFormat = Literal["local", "intl", "wa"]
_FORMATS = ("local", "intl", "wa")

_SEPARATORS = str.maketrans("", "", " \t\u00a0\u2009\u202f-.()")
_SUBSCRIBER = re.compile(r"^8\d{8,11}$", re.ASCII)
_COUNTRY_PREFIXES = ("+62", "0062", "62")


def _subscriber(value: object) -> str | None:
    """The number without country code or trunk zero ("81234567890")."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        s = str(value)
    elif isinstance(value, float):
        # An Excel column that lost its leading zero: 81234567890.0.
        if not math.isfinite(value) or value != math.trunc(value) or value < 0 or value > 1e15:
            return None
        s = str(int(value))
    elif isinstance(value, str):
        s = value.strip().translate(_SEPARATORS)
    else:
        return None
    for prefix in _COUNTRY_PREFIXES:
        if s.startswith(prefix):
            s = s[len(prefix) :]
            break
    # A trunk zero, also when written after the country code: +62 (0)812...
    s = s.removeprefix("0")
    return s if _SUBSCRIBER.match(s) else None


def normalize_phone(
    value: object, *, format: PhoneFormat = "local", strict: bool = False
) -> str | None:
    """Write an Indonesian mobile number in one format.

    >>> normalize_phone("+62 812-3456-7890")
    '081234567890'
    >>> normalize_phone("0812 3456 7890", format="intl")
    '+6281234567890'
    >>> normalize_phone("0812.3456.7890", format="wa")
    '6281234567890'

    Only mobile numbers (8 followed by 8 to 11 digits after the prefix) are
    read; landlines and foreign numbers give ``None``, or raise
    :class:`IndoParseError` when ``strict=True``. Blank input gives ``None``.
    """
    check_option("format", format, _FORMATS)
    if is_blank(value):
        return None
    subscriber = _subscriber(value)
    if subscriber is None:
        if strict:
            raise IndoParseError(value, "phone")
        return None
    if format == "intl":
        return "+62" + subscriber
    if format == "wa":
        return "62" + subscriber
    return "0" + subscriber
