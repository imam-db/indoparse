# indoparse

Library Python kecil untuk membaca data Indonesia yang berantakan (rupiah, angka `1.500.000,50`, tanggal dengan nama bulan Indonesia, nomor HP). Fungsi murni, nol dependensi runtime, Python ≥ 3.10. Dirawat best-effort: jaga cakupan tetap kecil.

## Perintah

- `uv run pytest` — tes tabel, property test `hypothesis`, dan doctest di `src/`
- `uv run ruff check` dan `uv run ruff format --check` — lint dan format
- `uv build` — membuat sdist dan wheel di `dist/`
- CI: `.github/workflows/ci.yml` menjalankan lint, tes (Python 3.10–3.13), dan build di setiap push ke `main` dan PR

## Struktur

- `src/indoparse/` — `numbers.py` (angka, rupiah, format), `dates.py`, `phone.py`, `nik.py` (NIK dan tabel kode provinsi), `_errors.py`; API publik diekspor dari `__init__.py`
- `tests/` — satu file per modul plus `test_properties.py`
- `docs/specs/` — spesifikasi; `docs/adr/` — keputusan; `docs/roadmap.md` — status

## Aturan

- **Jangan menambah dependensi runtime** (ADR 0001). Dependensi opsional hanya sebagai *extra*.
- Setiap parser: argumen pertama nilai, sisanya keyword-only; `strict=False` mengembalikan `None`, `strict=True` melempar `IndoParseError`; nilai kosong selalu `None`; opsi tidak dikenal melempar `ValueError` (ADR 0002).
- Setiap aturan baru punya kasus di tabel tes; round trip format → parse dijaga property test.
- Mengubah perilaku yang sudah dirilis berarti perubahan versi sesuai SemVer dan dicatat di CHANGELOG.

## Aturan dokumentasi

- Setiap perubahan yang di-commit memperbarui `CHANGELOG.md` di commit yang sama.
- Keputusan yang sulit diubah dicatat sebagai ADR baru di `docs/adr/` (ADR yang diterima tidak diubah; buat yang baru dan tandai yang lama "Digantikan oleh NNNN").
- Fitur menengah ke atas punya spesifikasi di `docs/specs/` sebelum dikerjakan; status di `docs/roadmap.md`.
- Bahasa dokumen: Indonesia, kecuali `README.md` yang dwibahasa (Inggris lalu Indonesia). Pesan error dan docstring kode dalam bahasa Inggris. Peta dokumen: `docs/README.md`.
- Repo: github.com/imam-db/indoparse (publik), paket: pypi.org/project/indoparse. Rilis dengan tag `vX.Y.Z` (lihat `docs/rilis.md`); membuat tag rilis hanya setelah pemilik setuju.
- Commit tanpa baris `Co-Authored-By: Claude` (permintaan pemilik).
