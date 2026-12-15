"""parse_nik. Every NIK here is synthetic, built from the format rules, not
taken from real people's data."""

import dataclasses
import datetime as dt

import pytest
from hypothesis import given
from hypothesis import strategies as st

from indoparse import NIK, IndoParseError, parse_nik
from indoparse.nik import PROVINCES

TODAY = dt.date(2026, 12, 15)
NBSP = chr(0xA0)


def parse(value, **kwargs):
    return parse_nik(value, today=TODAY, **kwargs)


def test_reads_every_part():
    nik = parse("3171014101900001")
    assert nik == NIK(
        nik="3171014101900001",
        province_code="31",
        regency_code="3171",
        district_code="317101",
        province_name="DKI Jakarta",
        birth_date=dt.date(1990, 1, 1),
        sex="female",
        serial="0001",
    )
    assert str(nik) == "3171014101900001"
    with pytest.raises(dataclasses.FrozenInstanceError):
        nik.sex = "male"  # type: ignore[misc]


@pytest.mark.parametrize(
    "value",
    [
        "3171 0141 0190 0001",
        "3171.01.410190.0001",
        "3171-0141-0190-0001",
        f"{NBSP}3171{NBSP}0141{NBSP}0190{NBSP}0001 ",
        3171014101900001,
    ],
)
def test_separators_and_int_input(value):
    assert parse(value).nik == "3171014101900001"


@pytest.mark.parametrize(
    ("value", "born", "sex", "province"),
    [
        ("3273010101050002", dt.date(2005, 1, 1), "male", "Jawa Barat"),
        ("3171017101900001", dt.date(1990, 1, 31), "female", "DKI Jakarta"),
        ("3171012902000001", dt.date(2000, 2, 29), "male", "DKI Jakarta"),
        ("3171016902000001", dt.date(2000, 2, 29), "female", "DKI Jakarta"),
        ("3171012902040001", dt.date(2004, 2, 29), "male", "DKI Jakarta"),
        ("9471011508800001", dt.date(1980, 8, 15), "male", "Papua Tengah"),
        ("9105015508800001", dt.date(1980, 8, 15), "female", "Papua"),
        ("9601010101990001", dt.date(1999, 1, 1), "male", "Papua Barat Daya"),
        ("1101010101990001", dt.date(1999, 1, 1), "male", "Aceh"),
    ],
)
def test_birth_date_sex_and_province(value, born, sex, province):
    nik = parse(value)
    assert (nik.birth_date, nik.sex, nik.province_name) == (born, sex, province)


@pytest.mark.parametrize(
    ("value", "born"),
    [
        ("3171011512260001", dt.date(2026, 12, 15)),  # exactly today
        ("3171011612260001", dt.date(1926, 12, 16)),  # a day later: last century
        ("3171010101270001", dt.date(1927, 1, 1)),
        ("3171010101000001", dt.date(2000, 1, 1)),
    ],
)
def test_century_is_the_most_recent_one_not_in_the_future(value, born):
    assert parse(value).birth_date == born


def test_century_follows_today():
    assert parse_nik("3171010101050001", today=dt.date(2004, 6, 1)).birth_date == dt.date(
        1905, 1, 1
    )
    # 29 February 2000 is in the future and 1900 was not a leap year.
    assert parse_nik("3171012902000001", today=dt.date(1999, 1, 1)) is None


def test_today_defaults_to_the_real_date():
    assert parse_nik("3171014101900001").birth_date == dt.date(1990, 1, 1)


UNREADABLE = [
    "317101410190001",  # 15 digits
    "31710141019000011",  # 17 digits
    "31710141019000O1",  # a letter O
    "3171 0141 0190 0001 x",
    3171014101900001.0,  # Excel numbers lose the last digit
    True,
    ["3171014101900001"],
    "1071014101900001",  # no province 10
    "2071014101900001",
    "9971014101900001",
    "3100014101900001",  # regency 00
    "3171004101900001",  # district 00
    "3171010001900001",  # day 00
    "3171013201900001",  # day 32
    "3171014001900001",  # day 40
    "3171017201900001",  # day 72
    "3171010100900001",  # month 00
    "3171010113900001",  # month 13
    "3171013102900001",  # 31 February
    "3171012902230001",  # 29 February 2023 and 1923
    "3171014101900000",  # serial 0000
]


@pytest.mark.parametrize("value", UNREADABLE)
def test_unreadable_lenient_and_strict(value):
    assert parse(value) is None
    with pytest.raises(IndoParseError) as info:
        parse(value, strict=True)
    assert info.value.kind == "nik"
    assert "NIK" in str(info.value)


@pytest.mark.parametrize("blank", [None, "", "  "])
def test_blank_is_none_in_both_modes(blank):
    assert parse(blank) is None
    assert parse(blank, strict=True) is None


def test_province_table():
    assert len(PROVINCES) == 38
    assert all(len(code) == 2 and code.isdigit() for code in PROVINCES)


@st.composite
def nik_parts(draw):
    province = draw(st.sampled_from(sorted(PROVINCES)))
    regency = draw(st.integers(1, 99))
    district = draw(st.integers(1, 99))
    # Within the last 99 years, so the century is never ambiguous.
    born = draw(st.dates(min_value=TODAY.replace(year=TODAY.year - 99), max_value=TODAY))
    female = draw(st.booleans())
    serial = draw(st.integers(1, 9999))
    day = born.day + (40 if female else 0)
    text = (
        f"{province}{regency:02d}{district:02d}"
        f"{day:02d}{born.month:02d}{born.year % 100:02d}{serial:04d}"
    )
    return text, province, born, female, serial


@given(nik_parts(), st.sampled_from(["", " ", ".", "-"]))
def test_built_niks_read_back(parts, sep):
    text, province, born, female, serial = parts
    written = sep.join([text[:4], text[4:6], text[6:12], text[12:]])
    nik = parse(written)
    assert nik is not None
    assert nik.nik == text
    assert nik.province_code == province
    assert nik.district_code == text[:6]
    assert nik.birth_date == born
    assert nik.sex == ("female" if female else "male")
    assert nik.serial == f"{serial:04d}"
