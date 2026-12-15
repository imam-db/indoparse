"""Parse messy Indonesian data: rupiah amounts, 1.500.000,50 numbers,
"17 Agustus 1945" dates, mobile numbers and NIKs. Pure functions, no dependencies."""

from ._errors import IndoParseError
from .dates import format_date, parse_date
from .nik import NIK, parse_nik
from .numbers import format_number, format_rupiah, infer_number_style, parse_number, parse_rupiah
from .phone import normalize_phone

__version__ = "0.2.0"

__all__ = [
    "NIK",
    "IndoParseError",
    "__version__",
    "format_date",
    "format_number",
    "format_rupiah",
    "infer_number_style",
    "normalize_phone",
    "parse_date",
    "parse_nik",
    "parse_number",
    "parse_rupiah",
]
