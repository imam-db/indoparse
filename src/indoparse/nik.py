"""Indonesian national identity numbers (NIK): a format check that also reads
the region, birth date and sex written into the number."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from typing import Literal

from ._errors import IndoParseError, is_blank

# Province codes and today's names, from the Kemendagri region-code decrees
# (Kepmendagri 100.1.1-6117 Tahun 2022 and its 2025 update, which adds Papua
# Barat Daya). A NIK keeps its code when a province is split, so every code
# ever used is accepted. Before the 2022 split, 91 was Papua Barat and 94 was
# Papua; the names here are the current ones.
PROVINCES: dict[str, str] = {
    "11": "Aceh",
    "12": "Sumatera Utara",
    "13": "Sumatera Barat",
    "14": "Riau",
    "15": "Jambi",
    "16": "Sumatera Selatan",
    "17": "Bengkulu",
    "18": "Lampung",
    "19": "Kepulauan Bangka Belitung",
    "21": "Kepulauan Riau",
    "31": "DKI Jakarta",
    "32": "Jawa Barat",
    "33": "Jawa Tengah",
    "34": "DI Yogyakarta",
    "35": "Jawa Timur",
    "36": "Banten",
    "51": "Bali",
    "52": "Nusa Tenggara Barat",
    "53": "Nusa Tenggara Timur",
    "61": "Kalimantan Barat",
    "62": "Kalimantan Tengah",
    "63": "Kalimantan Selatan",
    "64": "Kalimantan Timur",
    "65": "Kalimantan Utara",
    "71": "Sulawesi Utara",
    "72": "Sulawesi Tengah",
    "73": "Sulawesi Selatan",
    "74": "Sulawesi Tenggara",
    "75": "Gorontalo",
    "76": "Sulawesi Barat",
    "81": "Maluku",
    "82": "Maluku Utara",
    "91": "Papua",
    "92": "Papua Barat",
    "93": "Papua Selatan",
    "94": "Papua Tengah",
    "95": "Papua Pegunungan",
    "96": "Papua Barat Daya",
}

_SEPARATORS = str.maketrans("", "", " \t\u00a0\u2009\u202f.-")
_SIXTEEN_DIGITS = re.compile(r"^\d{16}$", re.ASCII)


@dataclass(frozen=True, slots=True)
class NIK:
    """A NIK that passed the format check, with what is written into it.

    Attributes:
        nik: the 16 digits, without separators.
        province_code: ``"31"``.
        regency_code: province and regency/city, ``"3171"``.
        district_code: province, regency/city and district, ``"317101"``.
        province_name: today's name of the province for this code. For NIKs
            issued in Papua before the 2022 split it can differ from where the
            NIK was issued: 91 was Papua Barat and 94 was Papua then.
        birth_date: the birth date; the century is guessed (see :func:`parse_nik`).
        sex: ``"male"`` or ``"female"`` (L or P on the KTP); women have 40 added
            to the day of birth.
        serial: the last four digits, ``"0001"``.
    """

    nik: str
    province_code: str
    regency_code: str
    district_code: str
    province_name: str
    birth_date: dt.date
    sex: Literal["male", "female"]
    serial: str

    def __str__(self) -> str:
        return self.nik


def _digits(value: object) -> str | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        # A float is rejected on purpose: Excel keeps 15 significant digits,
        # so a NIK stored as a number has already lost its last digit.
        return str(value)
    if isinstance(value, str):
        return value.strip().translate(_SEPARATORS)
    return None


def _birth_date(day: int, month: int, yy: int, today: dt.date) -> dt.date | None:
    """The most recent date with these digits that is not after today."""
    for century in (2000, 1900):
        try:
            born = dt.date(century + yy, month, day)
        except ValueError:
            continue  # 29 February in a year that isn't a leap year
        if born <= today:
            return born
    return None


def _read(value: object, today: dt.date) -> NIK | None:
    s = _digits(value)
    if s is None or not _SIXTEEN_DIGITS.match(s):
        return None
    province = s[:2]
    if province not in PROVINCES or s[2:4] == "00" or s[4:6] == "00" or s[12:] == "0000":
        return None
    day = int(s[6:8])
    female = day > 40
    if female:
        day -= 40
    born = _birth_date(day, int(s[8:10]), int(s[10:12]), today)
    if born is None:
        return None
    return NIK(
        nik=s,
        province_code=province,
        regency_code=s[:4],
        district_code=s[:6],
        province_name=PROVINCES[province],
        birth_date=born,
        sex="female" if female else "male",
        serial=s[12:],
    )


def parse_nik(value: object, *, strict: bool = False, today: dt.date | None = None) -> NIK | None:
    """Check the format of a NIK and read what is written into it.

    >>> import datetime
    >>> nik = parse_nik("3171 0141 0190 0001", today=datetime.date(2026, 12, 15))
    >>> nik.province_name, nik.birth_date, nik.sex
    ('DKI Jakarta', datetime.date(1990, 1, 1), 'female')

    This checks the format only: a NIK that passes is not necessarily
    registered (a NIK has no check digit). Spaces, dots and dashes are
    ignored. ``int`` input is accepted, ``float`` is not, because Excel keeps
    only 15 significant digits and a NIK stored as a number has lost its last
    digit.

    The century of the birth year is the most recent one that doesn't put the
    birth date after ``today`` (default: ``date.today()``), so anyone aged 100
    or more reads as 100 years younger.

    Returns ``None`` for blank input; values that don't pass give ``None``, or
    raise :class:`IndoParseError` when ``strict=True``.
    """
    if is_blank(value):
        return None
    result = _read(value, today or dt.date.today())
    if result is None and strict:
        raise IndoParseError(value, "nik")
    return result
