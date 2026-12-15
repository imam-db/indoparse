import pytest

from indoparse import IndoParseError, normalize_phone

# From Excel Validator's normalizephone_test.go, plus the zero after the country code.
SAME_NUMBER = [
    "0812-3456-7890",
    "+62 812 3456 7890",
    "62812.3456.7890",
    "0062 812 3456 7890",
    "(0812) 3456 7890",
    "812 3456 7890",
    "081234567890",
    "+62 (0)812 3456 7890",
    "62 0812 3456 7890",
    "\u00a00812\u00a03456\u00a07890 ",
    81234567890,
    81234567890.0,
]


@pytest.mark.parametrize("value", SAME_NUMBER)
def test_every_input_shape(value):
    assert normalize_phone(value) == "081234567890"


@pytest.mark.parametrize(
    ("fmt", "expected"),
    [("local", "081234567890"), ("intl", "+6281234567890"), ("wa", "6281234567890")],
)
def test_formats(fmt, expected):
    assert normalize_phone("0812 3456 7890", format=fmt) == expected


def test_shortest_and_longest():
    assert normalize_phone("0812345678", format="intl") == "+62812345678"
    assert normalize_phone("0812345678901", format="intl") == "+62812345678901"


UNREADABLE = [
    "021-5551234",
    "+1 415 555 0100",
    "08789O123456",
    "0812",
    "081234567",
    "08123456789012345",
    "0812 3456 7890 ext 1",
    "00812345678",
    81234567890.5,
    -81234567890,
    True,
    float("inf"),
    ["0812"],
]


@pytest.mark.parametrize("value", UNREADABLE)
def test_unreadable_lenient_and_strict(value):
    assert normalize_phone(value) is None
    with pytest.raises(IndoParseError) as info:
        normalize_phone(value, strict=True)
    assert info.value.kind == "phone"


@pytest.mark.parametrize("blank", [None, "", "  "])
def test_blank_is_none_in_both_modes(blank):
    assert normalize_phone(blank) is None
    assert normalize_phone(blank, strict=True) is None


def test_unknown_format_raises():
    with pytest.raises(ValueError, match="invalid format"):
        normalize_phone("0812", format="e164")  # type: ignore[arg-type]
