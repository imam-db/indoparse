"""Dates with Indonesian (or English) month names, and numeric dates read
day-first as Indonesian files are written. Independent of the system locale."""

from __future__ import annotations

import datetime as dt
import re
from typing import Literal

from ._errors import IndoParseError, check_option, is_blank

Order = Literal["auto", "dmy", "mdy", "ymd"]
_ORDERS = ("auto", "dmy", "mdy", "ymd")

_MONTHS: dict[str, int] = {
    # Indonesian
    "januari": 1,
    "februari": 2,
    "pebruari": 2,
    "peb": 2,
    "maret": 3,
    "mei": 5,
    "juni": 6,
    "juli": 7,
    "agustus": 8,
    "agu": 8,
    "agt": 8,
    "ags": 8,
    "agus": 8,
    "oktober": 10,
    "okt": 10,
    "nopember": 11,
    "nop": 11,
    "desember": 12,
    "des": 12,
    # Shared and English
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

_MONTH_NAMES = (
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
)
_MONTH_SHORT = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")
# date.weekday(): Monday is 0.
_DAY_NAMES = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")

_LEADING_DAY = re.compile(
    r"^(senin|selasa|rabu|kamis|jumat|jum'at|jum\u2019at|sabtu|minggu|ahad|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"mon|tue|wed|thu|fri|sat|sun)\b\s*,?\s*",
    re.IGNORECASE,
)
# A time after the date: " 08:30", " 08.30.00", "T08:30:00.123+07:00", "Z".
_TRAILING_TIME = re.compile(
    r"(?:\s+|T)\d{1,2}[:.]\d{2}(?:[:.]\d{2}(?:\.\d+)?)?\s*(?:Z|[+-]\d{2}:?\d{2})?$",
    re.IGNORECASE | re.ASCII,
)
_NUMERIC = re.compile(r"^(\d{1,4})([/.-])(\d{1,2})\2(\d{1,4})$", re.ASCII)
_DAY_MONTH_YEAR = re.compile(
    r"^(\d{1,2})[\s./-]+([a-z]+)\.?,?[\s./-]+(\d{4}|\d{2})$", re.IGNORECASE | re.ASCII
)
_MONTH_DAY_YEAR = re.compile(
    r"^([a-z]+)\.?\s+(\d{1,2}),?\s+(\d{4}|\d{2})$", re.IGNORECASE | re.ASCII
)


def _year(text: str) -> int:
    """Two-digit years only come with month names: 00-68 is 20xx, 69-99 is 19xx."""
    year = int(text)
    if len(text) == 2:
        year += 2000 if year < 69 else 1900
    return year


def _make(year: int, month: int, day: int) -> dt.date | None:
    try:
        return dt.date(year, month, day)
    except ValueError:
        return None


def _with_month_name(s: str) -> dt.date | None:
    if m := _DAY_MONTH_YEAR.match(s):
        day, name, year = m.groups()
    elif m := _MONTH_DAY_YEAR.match(s):
        name, day, year = m.groups()
    else:
        return None
    month = _MONTHS.get(name.lower())
    if month is None:
        return None
    return _make(_year(year), month, int(day))


def _numeric(s: str, order: str) -> dt.date | None:
    m = _NUMERIC.match(s)
    if not m:
        return None
    first, _, middle, last = m.groups()
    if order == "ymd":
        if len(first) != 4 or len(last) > 2:
            return None
        return _make(int(first), int(middle), int(last))
    if len(last) != 4 or len(first) > 2:
        return None
    if order == "dmy":
        return _make(int(last), int(middle), int(first))
    return _make(int(last), int(first), int(middle))


def _read(s: str, order: str) -> dt.date | None:
    if order == "ymd":
        return _numeric(s, "ymd")
    if order in ("dmy", "mdy"):
        return _numeric(s, order) or _with_month_name(s)
    return (
        _numeric(s, "ymd")
        or _numeric(s, "dmy")
        or _with_month_name(s)
        # Month-first last: only dates that can't be day-first (05/15/1996).
        or _numeric(s, "mdy")
    )


def parse_date(value: object, *, order: Order = "auto", strict: bool = False) -> dt.date | None:
    """Read a date, with Indonesian or English month names.

    >>> parse_date("17 Agustus 1945")
    datetime.date(1945, 8, 17)
    >>> parse_date("Rabu, 15 Mei 96")
    datetime.date(1996, 5, 15)
    >>> parse_date("05/11/1994")  # day first, as Indonesian files are written
    datetime.date(1994, 11, 5)

    ``order`` picks how numeric dates are read: ``"auto"`` tries year-first,
    then day-first, then month-first only for dates that can't be day-first.
    A leading day name is dropped and a trailing time is ignored. Returns
    ``None`` for blank input; values that don't read give ``None``, or raise
    :class:`IndoParseError` when ``strict=True``.
    """
    check_option("order", order, _ORDERS)
    if is_blank(value):
        return None
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    result = None
    if isinstance(value, str):
        s = _LEADING_DAY.sub("", value.strip())
        s = _TRAILING_TIME.sub("", s).strip()
        result = _read(s, order)
    if result is None and strict:
        raise IndoParseError(value, "date")
    return result


def format_date(value: dt.date, *, weekday: bool = False, short: bool = False) -> str:
    """Write a date the Indonesian way.

    >>> import datetime
    >>> format_date(datetime.date(1996, 5, 15), weekday=True)
    'Rabu, 15 Mei 1996'
    >>> format_date(datetime.date(1945, 8, 17), short=True)
    '17 Agu 1945'
    """
    if not isinstance(value, dt.date):
        raise TypeError(f"expected a date, got {type(value).__name__}")
    month = (_MONTH_SHORT if short else _MONTH_NAMES)[value.month - 1]
    # Four-digit years, so year 12 is never read back as 2012.
    text = f"{value.day} {month} {value.year:04d}"
    if weekday:
        text = f"{_DAY_NAMES[value.weekday()]}, {text}"
    return text
