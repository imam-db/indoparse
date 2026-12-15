import datetime as dt

import pytest

from indoparse import IndoParseError, format_date, parse_date

MAY_15_1996 = dt.date(1996, 5, 15)

# From Excel Validator's dates_id_test.go, plus a few more shapes.
SAME_DAY = [
    "15 Mei 1996",
    "15 mei 1996",
    "15 MEI 1996",
    "15-Mei-1996",
    "15 Mei 96",
    "15-mei-96",
    "15/Mei/1996",
    "15 Mei, 1996",
    "Rabu, 15 Mei 1996",
    "rabu 15 Mei 1996",
    "Wednesday, 15 May 1996",
    "15 May 1996",
    "Mei 15, 1996",
    "May 15 1996",
    "15/05/1996",
    "15-05-1996",
    "15.05.1996",
    "1996-05-15",
    "1996/05/15",
    "1996.5.15",
    "05/15/1996",
    "15/05/1996 00:00:00",
    "15 Mei 1996 08.30",
    "1996-05-15T08:30:00",
    "1996-05-15T08:30:00.123+07:00",
    "1996-05-15 08:30:00Z",
    "  15 Mei 1996  ",
]


@pytest.mark.parametrize("text", SAME_DAY)
def test_reads_may_15_1996(text):
    assert parse_date(text) == MAY_15_1996


MONTHS = {
    "Januari": 1, "Jan": 1, "Februari": 2, "Feb": 2, "Pebruari": 2, "Peb": 2, "Maret": 3,
    "Mar": 3, "April": 4, "Apr": 4, "Mei": 5, "Juni": 6, "Jun": 6, "Juli": 7, "Jul": 7,
    "Agustus": 8, "Agu": 8, "Agt": 8, "Ags": 8, "Agus": 8, "Aug": 8, "September": 9, "Sep": 9,
    "Sept": 9, "Oktober": 10, "Okt": 10, "Oct": 10, "November": 11, "Nopember": 11, "Nov": 11,
    "Nop": 11, "Desember": 12, "Des": 12, "Dec": 12,
}  # fmt: skip


@pytest.mark.parametrize(("name", "month"), MONTHS.items())
def test_month_names(name, month):
    assert parse_date(f"1 {name} 2024") == dt.date(2024, month, 1)
    assert parse_date(f"1 {name}. 2024") == dt.date(2024, month, 1)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("17 Agustus 1945", dt.date(1945, 8, 17)),
        ("Jum'at, 1 Des 2023", dt.date(2023, 12, 1)),
        ("Jum\u2019at 1 Des 2023", dt.date(2023, 12, 1)),
        ("Ahad, 3 Des 2023", dt.date(2023, 12, 3)),
        ("1 Jan 00", dt.date(2000, 1, 1)),
        ("1 Jan 68", dt.date(2068, 1, 1)),
        ("1 Jan 69", dt.date(1969, 1, 1)),
        ("29 Februari 2024", dt.date(2024, 2, 29)),
    ],
)
def test_other_dates(text, expected):
    assert parse_date(text) == expected


def test_ambiguous_numeric_dates_are_day_first():
    assert parse_date("05/11/1994") == dt.date(1994, 11, 5)
    assert parse_date("05/11/1994", order="mdy") == dt.date(1994, 5, 11)


@pytest.mark.parametrize(
    ("text", "order", "expected"),
    [
        ("15/05/1996", "dmy", MAY_15_1996),
        ("15 Mei 1996", "dmy", MAY_15_1996),
        ("05/15/1996", "mdy", MAY_15_1996),
        ("1996-05-15", "ymd", MAY_15_1996),
        ("05/15/1996", "dmy", None),
        ("15/05/1996", "mdy", None),
        ("15 Mei 1996", "ymd", None),
        ("1996-05-15", "dmy", None),
    ],
)
def test_order(text, order, expected):
    assert parse_date(text, order=order) == expected


UNREADABLE = [
    "Mei 1996",
    "Agustus",
    "15 Mei",
    "Rabu",
    "31 Februari 2024",
    "29 Feb 2023",
    "32/01/2024",
    "13/13/2024",
    "15/05/96",
    "15/05-1996",
    "15 Foo 1996",
    "1996-05",
    "hari ini",
    "15 Mei 1996 lalu",
]


@pytest.mark.parametrize("text", UNREADABLE)
def test_unreadable_lenient_and_strict(text):
    assert parse_date(text) is None
    with pytest.raises(IndoParseError) as info:
        parse_date(text, strict=True)
    assert info.value.kind == "date"
    assert info.value.value == text


@pytest.mark.parametrize("blank", [None, "", "  "])
def test_blank_is_none_in_both_modes(blank):
    assert parse_date(blank) is None
    assert parse_date(blank, strict=True) is None


def test_date_objects_pass_through():
    assert parse_date(MAY_15_1996) == MAY_15_1996
    assert parse_date(dt.datetime(1996, 5, 15, 8, 30)) == MAY_15_1996
    assert parse_date(19960515) is None
    with pytest.raises(IndoParseError):
        parse_date(19960515, strict=True)


def test_unknown_order_raises():
    with pytest.raises(ValueError, match="invalid order"):
        parse_date("15/05/1996", order="ydm")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, "15 Mei 1996"),
        ({"weekday": True}, "Rabu, 15 Mei 1996"),
        ({"short": True}, "15 Mei 1996"),
        ({"weekday": True, "short": True}, "Rabu, 15 Mei 1996"),
    ],
)
def test_format_date(kwargs, expected):
    assert format_date(MAY_15_1996, **kwargs) == expected


def test_format_date_details():
    assert format_date(dt.date(1945, 8, 17)) == "17 Agustus 1945"
    assert format_date(dt.date(1945, 8, 17), short=True) == "17 Agu 1945"
    assert format_date(dt.date(2023, 12, 3), weekday=True) == "Minggu, 3 Desember 2023"
    assert format_date(dt.datetime(2024, 1, 1, 9, 0)) == "1 Januari 2024"
    assert format_date(dt.date(12, 3, 4)) == "4 Maret 0012"
    with pytest.raises(TypeError):
        format_date("15 Mei 1996")  # type: ignore[arg-type]
