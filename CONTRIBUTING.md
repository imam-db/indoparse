# Contributing to indoparse

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

---

## English

Thanks for helping. indoparse is maintained **best-effort** by one person, so the scope is deliberately small. Replies may take a while, and some good ideas will be declined to keep the library easy to maintain.

### Reporting a bug

The most useful report is **one value**: what you passed in, what you expected, and what you got. Use the bug report form. It becomes a test case.

```python
parse_rupiah("Rp 1,5jt")   # expected 1500000, got None
```

Please don't paste real personal data (NIKs, phone numbers, names). Change the digits so the value keeps its shape but no longer belongs to anyone.

### Asking for a new format

Open a feature request first and don't start with code. New formats are weighed against the [roadmap](docs/roadmap.md) and need a short spec in `docs/specs/` before they are built. Formats that need data that changes over time (region names, postal codes) have a high bar, because someone has to keep that data current.

Out of scope for now: verifying data against official sources, landlines, numbers written as words, times and time zones, and runtime dependencies.

### Pull requests

Small fixes with a test are welcome. For anything bigger, open an issue first.

1. `uv sync`, then make the change.
2. Add a test case to the table in `tests/` that fails without your change.
3. Run `uv run pytest`, `uv run ruff check` and `uv run ruff format --check`.
4. Add a line to `CHANGELOG.md` under the unreleased version (in Indonesian is ideal; English is fine and will be translated).

Rules the code follows: no runtime dependencies ([ADR 0001](docs/adr/0001-python-tanpa-dependensi.md)); every parser returns `None` when lenient and raises `IndoParseError` when `strict=True`, and blank input is always `None` ([ADR 0002](docs/adr/0002-api-strict-dan-lenient.md)).

By contributing you agree your work is released under the [MIT licence](LICENSE).

---

## Bahasa Indonesia

Terima kasih sudah mau membantu. indoparse dirawat **sebisanya (best-effort)** oleh satu orang, jadi cakupannya sengaja kecil. Balasan bisa lama, dan sebagian ide bagus akan ditolak supaya library tetap mudah dirawat.

### Melaporkan bug

Laporan yang paling berguna berisi **satu nilai**: input yang dimasukkan, hasil yang diharapkan, dan hasil yang didapat. Pakai formulir laporan bug; isinya langsung jadi kasus tes.

```python
parse_rupiah("Rp 1,5jt")   # diharapkan 1500000, hasilnya None
```

Jangan menempelkan data pribadi sungguhan (NIK, nomor HP, nama). Ganti digitnya supaya bentuknya tetap sama tapi bukan milik siapa pun.

### Meminta format baru

Buka permintaan fitur dulu, jangan langsung kode. Format baru ditimbang sesuai [roadmap](docs/roadmap.md) dan butuh spesifikasi singkat di `docs/specs/` sebelum dikerjakan. Format yang butuh data yang berubah dari waktu ke waktu (nama wilayah, kode pos) punya syarat lebih berat, karena datanya harus terus diperbarui.

Di luar cakupan untuk saat ini: verifikasi ke sumber resmi, telepon rumah, angka dalam kata, jam dan zona waktu, dan dependensi runtime.

### Pull request

Perbaikan kecil dengan tes sangat diterima. Untuk yang lebih besar, buka issue dulu.

1. `uv sync`, lalu buat perubahan.
2. Tambahkan kasus di tabel `tests/` yang gagal tanpa perubahan itu.
3. Jalankan `uv run pytest`, `uv run ruff check`, dan `uv run ruff format --check`.
4. Tambahkan satu baris di `CHANGELOG.md` di bawah versi yang belum dirilis.

Aturan kode: tanpa dependensi runtime ([ADR 0001](docs/adr/0001-python-tanpa-dependensi.md)); setiap parser mengembalikan `None` di mode lenient dan melempar `IndoParseError` dengan `strict=True`, dan nilai kosong selalu `None` ([ADR 0002](docs/adr/0002-api-strict-dan-lenient.md)).

Dengan berkontribusi, kamu setuju karyamu dirilis di bawah [lisensi MIT](LICENSE).
