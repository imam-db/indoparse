# Changelog

Semua perubahan penting dicatat di sini. Format mengikuti [Keep a Changelog](https://keepachangelog.com/id-ID/1.1.0/), versi mengikuti [Semantic Versioning](https://semver.org/lang/id/). Yang terbaru di atas.

| Tanggal | Versi / PR | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-15 | — | Spesifikasi cek NIK untuk v0.2 (disetujui) | [v0.2-nik](docs/specs/v0.2-nik.md) |
| 2026-12-15 | 0.1.0 | Rilis pertama (tag `v0.1.0`; terbit di PyPI menyusul): angka, rupiah, tanggal, nomor HP; repo publik, CI, rilis otomatis | [v0.1](docs/specs/v0.1.md), [0001](docs/adr/0001-python-tanpa-dependensi.md), [0002](docs/adr/0002-api-strict-dan-lenient.md), [0003](docs/adr/0003-lisensi-mit.md), [0004](docs/adr/0004-rilis-pypi-trusted-publishing.md) |

## Belum dirilis

### Ditambah

- Spesifikasi `parse_nik` untuk v0.2 ([v0.2-nik](docs/specs/v0.2-nik.md)), disetujui: hasil berupa objek `NIK` dengan `province_name` dan `sex` `"male"`/`"female"`.

## [0.1.0] - 2026-12-15

Rilis pertama, tag `v0.1.0`. Penerbitan ke PyPI tertunda: publisher Trusted Publishing di PyPI belum cocok, job publish akan dijalankan ulang setelah diperbaiki.


### Ditambah

- `parse_number`: angka gaya Indonesia (`1.500.000,50`) dan internasional (`1,500,000.50`), `style` `auto`/`id`/`intl`, awalan `Rp`/`IDR`, akhiran `,-`, spasi di dalam angka, negatif `-` dan `(…)`.
- `infer_number_style`: menebak gaya satu kolom.
- `parse_rupiah`: semua yang dibaca `parse_number` ditambah singkatan `rb`/`ribu`/`k`, `jt`/`juta`, `M`/`miliar`/`milyar`, `T`/`triliun`.
- `format_number`, `format_rupiah`: kebalikan dari parser, pembulatan half-up.
- `parse_date`: nama bulan Indonesia dan Inggris beserta singkatannya, nama hari di depan dibuang, tanggal angka hari di depan, `order` `auto`/`dmy`/`mdy`/`ymd`, bagian jam dibuang, tahun dua digit hanya bersama nama bulan.
- `format_date`: `"15 Mei 1996"`, opsi nama hari dan singkatan bulan.
- `normalize_phone`: nomor HP Indonesia ke format `local`/`intl`/`wa`, termasuk nol setelah kode negara (`+62 (0)812…`) dan angka yang kehilangan nol di depan.
- Mode lenient (bawaan, `None`) dan strict (`IndoParseError`); nilai kosong selalu `None`.
- Tes tabel (kasus dari Excel Validator) dan property test `hypothesis` (round trip format → parse, konsistensi strict/lenient), doctest, `ruff`.
- Dokumentasi: README dwibahasa, spesifikasi v0.1, ADR 0001–0003, roadmap, peta dokumen, `CLAUDE.md`.
- Repo publik [imam-db/indoparse](https://github.com/imam-db/indoparse).
- CI GitHub Actions (`.github/workflows/ci.yml`): `ruff check` dan `ruff format --check`, `pytest` di Python 3.10–3.13, dan `uv build`, pada push ke `main` dan setiap pull request. Memakai `actions/checkout@v7` dan `astral-sh/setup-uv@v10.4.2` (Node 24).
- Rilis otomatis (`.github/workflows/release.yml`): tag `vX.Y.Z` memeriksa versi, menjalankan lint dan tes, membangun paket, lalu menerbitkannya ke PyPI lewat Trusted Publishing ([ADR 0004](docs/adr/0004-rilis-pypi-trusted-publishing.md)). Panduan rilis di `docs/rilis.md`.
- Lencana CI dan PyPI di README (lencana PyPI baru aktif setelah terbit), `.gitattributes` (akhir baris LF).
