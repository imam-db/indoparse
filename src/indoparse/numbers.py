"""Numbers and rupiah amounts written the Indonesian way (1.500.000,50) or the
international way (1,500,000.50)."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Literal

from ._errors import IndoParseError, check_option, is_blank

Style = Literal["auto", "id", "intl"]
Number = int | float

_STYLES = ("auto", "id", "intl")

_RUPIAH_PREFIX = re.compile(r"^(rp\.?|idr)", re.IGNORECASE)
# Spaces people put inside amounts: normal, tab, non-breaking, thin, narrow no-break.
_SPACES = str.maketrans("", "", " \t\u00a0\u2009\u202f")

_ID_NUMBER = re.compile(r"^(\d{1,3}(\.\d{3})+|\d+)(,\d+)?$", re.ASCII)
_INTL_NUMBER = re.compile(r"^(\d{1,3}(,\d{3})+|\d+)(\.\d+)?$", re.ASCII)
# Values only the Indonesian style reads this way. "1.500" and "1,500" are
# left out: each style reads them, differently.
_CLEARLY_ID = re.compile(
    r"^\d{1,3}(\.\d{3}){2,}(,\d+)?$|^\d{1,3}(\.\d{3})+,\d+$|^\d+,(\d{1,2}|\d{4,})$",
    re.ASCII,
)

# Scale words after a rupiah amount: 15rb, 7,5 jt, 2 M. M is always miliar.
_SCALE = re.compile(
    r"^(?P<number>.*?)(?P<scale>ribu|rb|k|juta|jt|miliar|milyar|m|triliun|t)\.?$",
    re.IGNORECASE,
)
_SCALES: dict[str, int] = {
    "ribu": 10**3,
    "rb": 10**3,
    "k": 10**3,
    "juta": 10**6,
    "jt": 10**6,
    "miliar": 10**9,
    "milyar": 10**9,
    "m": 10**9,
    "triliun": 10**12,
    "t": 10**12,
}


def _clean(text: str) -> tuple[str, bool]:
    """Strip a rupiah sign, a trailing ",-", spaces and the sign.

    Returns the bare number text and whether the value is negative.
    """
    s = text.strip()
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative = True
        s = s[1:-1].strip()
    if s.startswith("-"):
        negative = not negative
        s = s[1:].strip()
    s = _RUPIAH_PREFIX.sub("", s).strip()
    if s.startswith("-"):
        negative = not negative
        s = s[1:]
    s = s.removesuffix(",-")
    return s.translate(_SPACES), negative


def _read(s: str, style: str) -> Decimal | None:
    """Read bare number text (no sign, no spaces) in one style."""
    if style == "id":
        if not _ID_NUMBER.match(s):
            return None
        s = s.replace(".", "").replace(",", ".")
    else:
        if not _INTL_NUMBER.match(s):
            return None
        s = s.replace(",", "")
    return Decimal(s)


def _read_styles(s: str, style: str) -> Decimal | None:
    if style == "auto":
        result = _read(s, "id")
        return result if result is not None else _read(s, "intl")
    return _read(s, style)


def _to_number(d: Decimal) -> Number:
    if d == d.to_integral_value():
        return int(d)
    return float(d)


def _passthrough(value: object) -> tuple[bool, Number | None]:
    """Handle values that are already numbers. Returns (handled, result)."""
    if isinstance(value, bool):
        return True, None
    if isinstance(value, int):
        return True, value
    if isinstance(value, float):
        return True, value if math.isfinite(value) else None
    if isinstance(value, Decimal):
        return True, _to_number(value) if value.is_finite() else None
    return False, None


def _fail(value: object, kind: str, strict: bool) -> None:
    if strict:
        raise IndoParseError(value, kind)  # type: ignore[arg-type]
    return None


def _is_nan(value: object) -> bool:
    return (isinstance(value, float) and math.isnan(value)) or (
        isinstance(value, Decimal) and value.is_nan()
    )


def parse_number(value: object, *, style: Style = "auto", strict: bool = False) -> Number | None:
    """Read a number written the Indonesian or international way.

    >>> parse_number("1.500.000,50")
    1500000.5
    >>> parse_number("Rp 15.000,-")
    15000
    >>> parse_number("(1,000)", style="intl")
    -1000

    With ``style="auto"`` the Indonesian style is tried first, so ``"1.500"`` is
    1500 and ``"1,500"`` is 1.5. Use ``style="intl"`` or
    :func:`infer_number_style` for international data.

    Returns ``int`` when there is no fraction, ``float`` otherwise, and
    ``None`` for blank input (and NaN). Values that don't read give ``None``,
    or raise :class:`IndoParseError` when ``strict=True``.
    """
    check_option("style", style, _STYLES)
    if is_blank(value) or _is_nan(value):
        return None
    handled, result = _passthrough(value)
    if handled:
        return result if result is not None else _fail(value, "number", strict)
    if not isinstance(value, str):
        return _fail(value, "number", strict)
    s, negative = _clean(value)
    d = _read_styles(s, style)
    if d is None:
        return _fail(value, "number", strict)
    return _to_number(-d if negative else d)


def parse_rupiah(value: object, *, style: Style = "auto", strict: bool = False) -> Number | None:
    """Read a rupiah amount, including short scale words.

    >>> parse_rupiah("Rp7,5 jt")
    7500000
    >>> parse_rupiah("Rp 15rb")
    15000
    >>> parse_rupiah("2,5 M")  # M is miliar, never million
    2500000000

    Scale words (any case, with or without a space or a final dot): ``rb``,
    ``ribu``, ``k`` (thousand); ``jt``, ``juta`` (million); ``M``, ``miliar``,
    ``milyar`` (billion); ``T``, ``triliun`` (trillion). Everything else works
    as in :func:`parse_number`.
    """
    check_option("style", style, _STYLES)
    if is_blank(value) or _is_nan(value):
        return None
    handled, result = _passthrough(value)
    if handled:
        return result if result is not None else _fail(value, "rupiah", strict)
    if not isinstance(value, str):
        return _fail(value, "rupiah", strict)
    s, negative = _clean(value)
    scale = 1
    match = _SCALE.match(s)
    if match and match.group("number"):
        s = match.group("number").removesuffix(",-")
        scale = _SCALES[match.group("scale").lower()]
    d = _read_styles(s, style)
    if d is None:
        return _fail(value, "rupiah", strict)
    d *= scale
    return _to_number(-d if negative else d)


def _is_rupiah(text: str) -> bool:
    s = text.strip().lstrip("(-").strip()
    return bool(_RUPIAH_PREFIX.match(s)) or text.strip().rstrip(")").endswith(",-")


def infer_number_style(values: Iterable[object]) -> Literal["id", "intl"]:
    """Guess how a whole column is written.

    ``"id"`` if any text value is clearly Indonesian (``1.500.000``,
    ``1.500,50``, ``1,5``) or carries ``Rp``, ``IDR`` or ``,-``; otherwise
    ``"intl"``. Non-text values are ignored. Pass the result as ``style=`` so a
    lone ``"1.500"`` is read the column's way.

    >>> infer_number_style(["12.5", "1,500"])
    'intl'
    >>> infer_number_style(["1.500", "2,5"])
    'id'
    """
    for value in values:
        if not isinstance(value, str):
            continue
        if _is_rupiah(value):
            return "id"
        s, _ = _clean(value)
        if _CLEARLY_ID.match(s):
            return "id"
    return "intl"


def _decimal(value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, int | float | Decimal):
        raise TypeError(f"expected a number, got {type(value).__name__}")
    d = Decimal(repr(value)) if isinstance(value, float) else Decimal(value)
    if not d.is_finite():
        raise ValueError(f"cannot format {value!r}")
    return d


def _format(d: Decimal, decimals: int, style: str) -> tuple[str, str]:
    """Return (sign, digits) with separators in the given style."""
    if decimals < 0:
        raise ValueError("decimals must be zero or more")
    try:
        q = d.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    except InvalidOperation as e:  # pragma: no cover - only for enormous values
        raise ValueError(f"cannot format {d} with {decimals} decimals") from e
    sign = "-" if q < 0 else ""
    text = format(abs(q), f",.{decimals}f")
    if style == "id":
        text = text.translate(str.maketrans(",.", ".,"))
    return sign, text


def format_number(
    value: int | float | Decimal, *, decimals: int = 0, style: Literal["id", "intl"] = "id"
) -> str:
    """Write a number with separators, rounding half up.

    >>> format_number(1500000.5, decimals=2)
    '1.500.000,50'
    >>> format_number(1500000.5, decimals=2, style="intl")
    '1,500,000.50'
    """
    check_option("style", style, ("id", "intl"))
    sign, text = _format(_decimal(value), decimals, style)
    return sign + text


def format_rupiah(value: int | float | Decimal, *, decimals: int = 0, prefix: str = "Rp ") -> str:
    """Write a rupiah amount the Indonesian way.

    >>> format_rupiah(7500000)
    'Rp 7.500.000'
    >>> format_rupiah(-2500)
    '-Rp 2.500'
    """
    sign, text = _format(_decimal(value), decimals, "id")
    return sign + prefix + text
