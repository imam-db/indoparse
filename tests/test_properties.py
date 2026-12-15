"""Property tests: format → parse round trips, and lenient vs strict agreement."""

import datetime as dt
from decimal import ROUND_HALF_UP, Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from indoparse import (
    IndoParseError,
    format_date,
    format_number,
    format_rupiah,
    normalize_phone,
    parse_date,
    parse_nik,
    parse_number,
    parse_rupiah,
)

# Up to 10 integer digits and 4 decimals: 14 significant digits, which a float holds exactly.
decimals = st.integers(min_value=0, max_value=4)
amounts = st.decimals(
    min_value=Decimal("-9999999999"),
    max_value=Decimal("9999999999"),
    allow_nan=False,
    allow_infinity=False,
    places=4,
)


@given(st.integers(min_value=-(10**18), max_value=10**18))
def test_integers_round_trip(n):
    assert parse_number(format_number(n)) == n
    assert parse_number(format_number(n, style="intl"), style="intl") == n
    assert parse_rupiah(format_rupiah(n)) == n


@given(amounts, decimals)
def test_decimals_round_trip(x, places):
    expected = x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    for style in ("id", "intl"):
        result = parse_number(format_number(x, decimals=places, style=style), style=style)
        assert Decimal(str(result)) == expected


@given(amounts, decimals)
def test_indonesian_round_trips_in_auto_style(x, places):
    expected = x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    result = parse_number(format_number(x, decimals=places))
    assert Decimal(str(result)) == expected


@given(
    st.dates(min_value=dt.date(1000, 1, 1), max_value=dt.date(9999, 12, 31)),
    st.booleans(),
    st.booleans(),
)
def test_dates_round_trip(d, weekday, short):
    assert parse_date(format_date(d, weekday=weekday, short=short)) == d
    assert parse_date(d.isoformat()) == d
    assert parse_date(d.strftime("%d/%m/%Y"), order="dmy") == d


subscribers = st.from_regex(r"8[0-9]{8,11}", fullmatch=True)


@given(subscribers, st.sampled_from(["0", "+62", "62", "0062", "+62 (0)", ""]))
def test_phone_prefixes_and_formats_agree(subscriber, prefix):
    local = normalize_phone(prefix + subscriber)
    assert local == "0" + subscriber
    for fmt in ("local", "intl", "wa"):
        written = normalize_phone(local, format=fmt)
        assert normalize_phone(written) == local
        assert normalize_phone(written, format=fmt) == written  # idempotent


PARSERS = [parse_number, parse_rupiah, parse_date, normalize_phone, parse_nik]


@pytest.mark.parametrize("parse", PARSERS)
@given(text=st.text(max_size=40))
def test_lenient_never_raises_and_strict_agrees(parse, text):
    result = parse(text)
    if result is None and text.strip():
        with pytest.raises(IndoParseError):
            parse(text, strict=True)
    else:
        assert parse(text, strict=True) == result


@pytest.mark.parametrize("parse", PARSERS)
@given(text=st.from_regex(r"[0-9 .,()+\-/:Rpjtbmk]{1,20}", fullmatch=True))
def test_lenient_never_raises_on_number_like_text(parse, text):
    parse(text)
