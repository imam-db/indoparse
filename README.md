# indoparse

[![CI](https://github.com/imam-db/indoparse/actions/workflows/ci.yml/badge.svg)](https://github.com/imam-db/indoparse/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/indoparse)](https://pypi.org/project/indoparse/)
[![Python](https://img.shields.io/pypi/pyversions/indoparse)](https://pypi.org/project/indoparse/)

Parse messy Indonesian data: rupiah amounts, `1.500.000,50` numbers, `17 Agustus 1945` dates, mobile numbers, and NIKs. Pure functions, zero dependencies, Python 3.10+.

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

---

## English

### Install

> First PyPI release is pending. Until then: `pip install git+https://github.com/imam-db/indoparse@v0.1.0`

```bash
pip install indoparse
# or
uv add indoparse
```

### Examples

```python
from datetime import date
from indoparse import (
    parse_number, parse_rupiah, infer_number_style,
    parse_date, normalize_phone, parse_nik,
    format_number, format_rupiah, format_date,
)

parse_number("1.500.000,50")        # 1500000.5
parse_number("Rp 15.000,-")         # 15000
parse_number("(15.000)")            # -15000  (accounting negative)
parse_number("1,500,000.50")        # 1500000.5  (international style also works)

parse_rupiah("Rp7,5 jt")            # 7500000
parse_rupiah("Rp 15rb")             # 15000
parse_rupiah("2,5 M")               # 2500000000  (M is miliar, never million)

parse_date("17 Agustus 1945")       # date(1945, 8, 17)
parse_date("Rabu, 15 Mei 96")       # date(1996, 5, 15)
parse_date("05/11/1994")            # date(1994, 11, 5)  (day first)
parse_date("15/05/1996 00:00:00")   # date(1996, 5, 15)  (time is dropped)

normalize_phone("+62 812-3456-7890")             # '081234567890'
normalize_phone("0812 3456 7890", format="intl") # '+6281234567890'
normalize_phone("0812.3456.7890", format="wa")   # '6281234567890'

format_number(1500000.5, decimals=2)              # '1.500.000,50'
format_rupiah(7500000)                            # 'Rp 7.500.000'
format_date(date(1996, 5, 15), weekday=True)      # 'Rabu, 15 Mei 1996'
```

### NIK (national identity number)

```python
nik = parse_nik("3171 0141 0190 0001")  # synthetic example
nik.province_name   # 'DKI Jakarta'
nik.district_code   # '317101'
nik.birth_date      # date(1990, 1, 1)
nik.sex             # 'female'  (women have 40 added to the day of birth)
```

- `parse_nik` checks the **format** only. A NIK has no check digit, so a NIK that passes is not necessarily registered.
- Spaces, dots and dashes are ignored, and `int` input works. **`float` input is rejected**: Excel keeps only 15 significant digits, so a NIK stored as a number has already lost its last digit. Format the column as Text before typing or pasting NIKs.
- The birth year's century is the most recent one that isn't in the future (pass `today=` for a fixed reference). Anyone aged 100 or more reads as 100 years younger.
- `province_name` is today's name for the code. For NIKs issued in Papua before the 2022 split, code `91` was Papua Barat and `94` was Papua.

### Lenient by default, strict when you ask

Every parser returns `None` for a value it can't read. Pass `strict=True` to get an `IndoParseError` (a `ValueError`) instead:

```python
parse_number("abc")                 # None
parse_number("abc", strict=True)    # IndoParseError: cannot read 'abc' as a number
```

Blank input (`None`, `""`, whitespace, and NaN for numbers) is missing data, not wrong data, so it returns `None` in both modes. Unknown options such as `style="eu"` always raise `ValueError`.

### What it reads

| Function | Reads |
| --- | --- |
| `parse_number` | `1.500.000,50`, `1,500,000.50`, `Rp`/`IDR` prefix, trailing `,-`, spaces inside the number, `-` and `(…)` negatives. `style="auto"` (default), `"id"` or `"intl"` |
| `infer_number_style` | Guesses `"id"` or `"intl"` for a whole column |
| `parse_rupiah` | Everything `parse_number` reads, plus `rb`/`ribu`/`k`, `jt`/`juta`, `M`/`miliar`/`milyar`, `T`/`triliun` |
| `parse_date` | Indonesian and English month names and abbreviations (`Mei`, `Agt`, `Agu`, `Okt`, `Des`, `Nopember`, …), a leading day name, numeric dates with `/`, `-` or `.`, ISO dates, a trailing time. `order="auto"` (default), `"dmy"`, `"mdy"` or `"ymd"` |
| `normalize_phone` | Indonesian mobile numbers with `0`, `+62`, `62`, `0062` or no prefix, any separators. `format="local"` (default), `"intl"` or `"wa"` |
| `parse_nik` | 16-digit NIKs with or without separators; returns a `NIK` with region codes, province name, birth date and sex |

### Things to know

- **`"1.500"` and `"1,500"` are ambiguous.** With `style="auto"` the Indonesian style is tried first, so `"1.500"` is 1500 and `"1,500"` is 1.5. For a column of international numbers use `style="intl"`, or let `infer_number_style(column)` decide once for the whole column:

  ```python
  column = ["1.500", "1.500.000", "2,5"]
  style = infer_number_style(column)                 # 'id'
  [parse_number(v, style=style) for v in column]     # [1500, 1500000, 2.5]
  ```
- **Numeric dates are day-first** in `auto` mode (`05/11/1994` is 5 November). Month-first is used only when day-first is impossible (`05/15/1996`), or with `order="mdy"`.
- **Two-digit years** are read only next to a month name: `00`–`68` → 20xx, `69`–`99` → 19xx.
- Number results are `int` when whole and `float` otherwise; parsing goes through `Decimal`, so separators add no rounding error.
- `normalize_phone` handles **mobile numbers only**. Landlines and foreign numbers return `None`.
- Parsing does not depend on the system locale.

### Maintenance

indoparse is maintained **best-effort** by one person. The scope is deliberately small so it can stay stable: bug reports with a failing example are very welcome; new formats are considered against the [roadmap](docs/roadmap.md). See [CONTRIBUTING](CONTRIBUTING.md) before opening an issue or pull request. Changes are listed in the [CHANGELOG](CHANGELOG.md).

### License

[MIT](LICENSE)

---

## Bahasa Indonesia

### Pasang

> Rilis pertama di PyPI masih tertunda. Sementara itu: `pip install git+https://github.com/imam-db/indoparse@v0.1.0`

```bash
pip install indoparse
# atau
uv add indoparse
```

### Contoh

```python
from datetime import date
from indoparse import (
    parse_number, parse_rupiah, infer_number_style,
    parse_date, normalize_phone, parse_nik,
    format_number, format_rupiah, format_date,
)

parse_number("1.500.000,50")        # 1500000.5
parse_number("Rp 15.000,-")         # 15000
parse_number("(15.000)")            # -15000  (negatif gaya akuntansi)

parse_rupiah("Rp7,5 jt")            # 7500000
parse_rupiah("Rp 15rb")             # 15000
parse_rupiah("2,5 M")               # 2500000000  (M = miliar)

parse_date("17 Agustus 1945")       # date(1945, 8, 17)
parse_date("Rabu, 15 Mei 96")       # date(1996, 5, 15)
parse_date("05/11/1994")            # date(1994, 11, 5)  (hari di depan)

normalize_phone("+62 812-3456-7890")             # '081234567890'
normalize_phone("0812 3456 7890", format="intl") # '+6281234567890'
normalize_phone("0812.3456.7890", format="wa")   # '6281234567890'

format_rupiah(7500000)                            # 'Rp 7.500.000'
format_date(date(1996, 5, 15), weekday=True)      # 'Rabu, 15 Mei 1996'
```

### NIK

```python
nik = parse_nik("3171 0141 0190 0001")  # contoh sintetis
nik.province_name   # 'DKI Jakarta'
nik.birth_date      # date(1990, 1, 1)
nik.sex             # 'female'  (perempuan: tanggal lahir +40)
```

- `parse_nik` hanya memeriksa **format**. NIK tidak punya digit pemeriksa, jadi NIK yang lolos belum tentu terdaftar.
- Spasi, titik, dan tanda hubung dibuang; input `int` diterima. **Input `float` ditolak**: Excel hanya menyimpan 15 digit angka penting, jadi NIK yang tersimpan sebagai angka sudah kehilangan digit terakhirnya. Format kolom sebagai Teks sebelum mengisi atau menempel NIK.
- Abad tahun lahir dipilih yang terbaru yang tidak di masa depan (isi `today=` untuk acuan tetap). Orang berusia 100 tahun ke atas terbaca 100 tahun lebih muda.
- `province_name` adalah nama provinsi saat ini untuk kodenya. Untuk NIK lama dari Papua sebelum pemekaran 2022, kode `91` adalah Papua Barat dan `94` adalah Papua.

### Longgar secara bawaan, ketat bila diminta

Semua parser mengembalikan `None` untuk nilai yang tidak terbaca. Dengan `strict=True`, parser melempar `IndoParseError` (turunan `ValueError`):

```python
parse_number("abc")                 # None
parse_number("abc", strict=True)    # IndoParseError
```

Nilai kosong (`None`, `""`, spasi, dan NaN untuk angka) dianggap data yang tidak ada, bukan data yang salah, jadi hasilnya `None` di kedua mode. Opsi yang tidak dikenal seperti `style="eu"` selalu melempar `ValueError`.

### Yang perlu diketahui

- **`"1.500"` dan `"1,500"` ambigu.** Dengan `style="auto"`, gaya Indonesia dicoba lebih dulu: `"1.500"` = 1500, `"1,500"` = 1,5. Untuk kolom berformat internasional, pakai `style="intl"` atau `infer_number_style(kolom)`.
- **Tanggal angka dibaca hari di depan** (`05/11/1994` = 5 November). Bulan di depan hanya dipakai bila hari di depan tidak mungkin (`05/15/1996`) atau dengan `order="mdy"`.
- **Tahun dua digit** hanya dibaca bersama nama bulan: `00`–`68` → 20xx, `69`–`99` → 19xx.
- Hasil angka berupa `int` bila bulat dan `float` bila ada pecahan; pembacaan memakai `Decimal`, jadi pemisah tidak menambah galat pembulatan.
- `normalize_phone` hanya untuk **nomor HP**. Telepon rumah dan nomor luar negeri menghasilkan `None`.
- Tidak bergantung pada locale sistem.

### Perawatan

indoparse dirawat **sebisanya (best-effort)** oleh satu orang. Cakupannya sengaja kecil supaya stabil. Laporan bug dengan contoh yang gagal sangat diterima; format baru dipertimbangkan sesuai [roadmap](docs/roadmap.md). Baca [CONTRIBUTING](CONTRIBUTING.md) sebelum membuka issue atau pull request. Perubahan dicatat di [CHANGELOG](CHANGELOG.md). Dokumentasi pengembangan (spesifikasi, ADR) ada di [`docs/`](docs/README.md).

### Lisensi

[MIT](LICENSE)
