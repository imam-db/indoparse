from decimal import Decimal

import pytest

from indoparse import (
    IndoParseError,
    format_number,
    format_rupiah,
    infer_number_style,
    parse_number,
    parse_rupiah,
)

# Cases from Excel Validator's parsenumber_test.go, plus a few more.
INDONESIAN = [
    ("1.500.000,50", 1500000.5),
    ("1.500", 1500),
    ("Rp 15.000,-", 15000),
    ("Rp.15.000", 15000),
    ("rp15.000", 15000),
    ("IDR 2.000.000", 2000000),
    ("1,5", 1.5),
    ("-1.500", -1500),
    ("(15.000)", -15000),
    ("Rp -2.500", -2500),
    ("-Rp 2.500", -2500),
    ("1 500 000", 1500000),
    ("1\u00a0500\u00a0000", 1500000),
    ("750", 750),
    ("  42  ", 42),
    ("0,05", 0.05),
]

INTERNATIONAL = [
    ("1,500,000.50", 1500000.5),
    ("1,500", 1500),
    ("12.5", 12.5),
    ("-3", -3),
    ("(1,000)", -1000),
]

UNREADABLE = ["abc", "1.50.0", "12-34", "1,5,0", "Rp", "-", "()", "1.500,00,0", "١٢٣"]


@pytest.mark.parametrize(("text", "expected"), INDONESIAN)
def test_indonesian_style(text, expected):
    assert parse_number(text, style="id") == expected
    assert parse_number(text) == expected


@pytest.mark.parametrize(("text", "expected"), INTERNATIONAL)
def test_international_style(text, expected):
    assert parse_number(text, style="intl") == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("12.5", 12.5), ("1,500,000.50", 1500000.5), ("1.500", 1500), ("1,500", 1.5)],
)
def test_auto_tries_indonesian_first(text, expected):
    assert parse_number(text) == expected


def test_result_types():
    assert type(parse_number("1.500")) is int
    assert type(parse_number("1,5")) is float
    assert type(parse_number("1.500,00")) is int
    # Decimal internally: no binary rounding from the separators.
    assert parse_number("0,1") == 0.1


@pytest.mark.parametrize("text", UNREADABLE)
def test_unreadable_lenient_and_strict(text):
    assert parse_number(text) is None
    with pytest.raises(IndoParseError) as info:
        parse_number(text, strict=True)
    assert info.value.value == text
    assert info.value.kind == "number"
    assert isinstance(info.value, ValueError)


def test_mixed_style_does_not_read_in_a_fixed_style():
    assert parse_number("1,500,000.50", style="id") is None
    assert parse_number("1.500.000,50", style="intl") is None


@pytest.mark.parametrize("blank", [None, "", "   ", float("nan"), Decimal("NaN")])
@pytest.mark.parametrize("fn", [parse_number, parse_rupiah])
def test_blank_is_none_in_both_modes(fn, blank):
    assert fn(blank) is None
    assert fn(blank, strict=True) is None


@pytest.mark.parametrize("fn", [parse_number, parse_rupiah])
def test_numbers_pass_through(fn):
    assert fn(42) == 42
    assert fn(2.5) == 2.5
    assert fn(Decimal("1.50")) == 1.5
    assert fn(Decimal("3")) == 3
    assert fn(True) is None
    assert fn(float("inf")) is None
    with pytest.raises(IndoParseError):
        fn(True, strict=True)
    with pytest.raises(IndoParseError):
        fn([1], strict=True)


@pytest.mark.parametrize("fn", [parse_number, parse_rupiah])
def test_unknown_style_raises_in_both_modes(fn):
    with pytest.raises(ValueError, match="invalid style"):
        fn("1", style="eu")


RUPIAH = [
    ("Rp 7.500.000", 7500000),
    ("Rp7,5 jt", 7500000),
    ("Rp 7,5jt", 7500000),
    ("7.5 juta", 7500000),
    ("Rp 15rb", 15000),
    ("15 ribu", 15000),
    ("15K", 15000),
    ("Rp 2,5 M", 2500000000),
    ("2 miliar", 2000000000),
    ("2 Milyar", 2000000000),
    ("1,2 T", 1200000000000),
    ("3 triliun", 3000000000000),
    ("Rp 1,1 jt", 1100000),
    ("Rp 1,25 jt.", 1250000),
    ("-Rp 5 jt", -5000000),
    ("(Rp 5 jt)", -5000000),
    ("Rp 1.500 jt", 1500000000),
    ("Rp 15.000,-", 15000),
    ("IDR 1,500,000.00", 1500000),
    ("Rp 15.000,50", 15000.5),
    ("0,5 rb", 500),
]


@pytest.mark.parametrize(("text", "expected"), RUPIAH)
def test_parse_rupiah(text, expected):
    result = parse_rupiah(text)
    assert result == expected
    assert type(result) is type(expected)


@pytest.mark.parametrize(
    "text", ["jt", "Rp jt", "abc", "15 jt jt", "15 x", "1.50.0 jt", "15 meter"]
)
def test_parse_rupiah_unreadable(text):
    assert parse_rupiah(text) is None
    with pytest.raises(IndoParseError) as info:
        parse_rupiah(text, strict=True)
    assert info.value.kind == "rupiah"


def test_parse_number_does_not_read_scale_words():
    assert parse_number("7,5 jt") is None


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (["1.500", "1.500.000", "2,5"], "id"),
        (["Rp 15.000", "2.500"], "id"),
        (["15.000,-"], "id"),
        (["(Rp 1.000)"], "id"),
        (["1,25"], "id"),
        (["12.5", "1,500", "7"], "intl"),
        (["1.500"], "intl"),
        ([1500, None, 2.5], "intl"),
        ([], "intl"),
    ],
)
def test_infer_number_style(values, expected):
    assert infer_number_style(values) == expected


def test_infer_then_parse_a_column():
    column = ["1.500", "1.500.000", "2,5"]
    style = infer_number_style(column)
    assert [parse_number(v, style=style) for v in column] == [1500, 1500000, 2.5]


@pytest.mark.parametrize(
    ("value", "kwargs", "expected"),
    [
        (1500000.5, {"decimals": 2}, "1.500.000,50"),
        (1500000.5, {"decimals": 2, "style": "intl"}, "1,500,000.50"),
        (1500, {}, "1.500"),
        (999, {}, "999"),
        (0.125, {"decimals": 2}, "0,13"),
        (2.5, {}, "3"),
        (-1234.5, {"decimals": 1}, "-1.234,5"),
        (-0.4, {}, "0"),
        (Decimal("1000000"), {}, "1.000.000"),
    ],
)
def test_format_number(value, kwargs, expected):
    assert format_number(value, **kwargs) == expected


def test_format_rupiah():
    assert format_rupiah(7500000) == "Rp 7.500.000"
    assert format_rupiah(-2500) == "-Rp 2.500"
    assert format_rupiah(15000.5, decimals=2) == "Rp 15.000,50"
    assert format_rupiah(15000, prefix="IDR ") == "IDR 15.000"


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), Decimal("NaN")])
def test_format_rejects_non_finite(bad):
    with pytest.raises(ValueError):
        format_number(bad)


def test_format_rejects_bad_arguments():
    with pytest.raises(TypeError):
        format_number("1500")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        format_rupiah(True)
    with pytest.raises(ValueError):
        format_number(1, decimals=-1)
    with pytest.raises(ValueError, match="invalid style"):
        format_number(1, style="eu")  # type: ignore[arg-type]
