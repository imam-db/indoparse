# Roadmap

indoparse dirawat best-effort, jadi roadmap ini berisi **kemungkinan**, bukan janji. Fitur menengah ke atas ditulis spesifikasinya di `docs/specs/` sebelum dikerjakan.

## Status

| Fitur | Versi | Status | Spesifikasi |
| --- | --- | --- | --- |
| `parse_number`, `infer_number_style`, `format_number` | 0.1 | Selesai | [v0.1](specs/v0.1.md) |
| `parse_rupiah` (termasuk `rb`, `jt`, `M`, `T`), `format_rupiah` | 0.1 | Selesai | [v0.1](specs/v0.1.md) |
| `parse_date`, `format_date` | 0.1 | Selesai | [v0.1](specs/v0.1.md) |
| `normalize_phone` (nomor HP) | 0.1 | Selesai | [v0.1](specs/v0.1.md) |
| Repo GitHub publik + CI (GitHub Actions) | 0.1 | Selesai | |
| Rilis ke PyPI (0.1.0) | 0.1 | Tertunda: publisher PyPI belum cocok | [ADR 0004](adr/0004-rilis-pypi-trusted-publishing.md) |

## Ide untuk v0.2

- **Cek NIK**: panjang 16 digit, kode wilayah, tanggal lahir yang tertanam (hari + 40 untuk perempuan), dan mengambil tanggal lahir serta jenis kelamin. Hanya pemeriksaan format, bukan verifikasi ke Dukcapil.
- **Kode pos**: 5 digit, rentang awal yang sah per provinsi.
- **Normalisasi nama provinsi dan kabupaten/kota**: `"DKI"`, `"Jakarta"`, `"Prov. Jawa Barat"`, `"Kab. Bandung"` vs `"Kota Bandung"`, dengan tabel kode Kemendagri. Perlu memutuskan sumber data dan cara memperbaruinya (calon ADR).
- **Helper pandas opsional** (`pip install indoparse[pandas]`): mis. `parse_number_series(s)` yang memanggil `infer_number_style` sekali per kolom. Tetap tanpa dependensi wajib (ADR 0001).
- Opsi hasil `Decimal` untuk `parse_number`/`parse_rupiah` (lihat ADR 0002).

## Di luar rencana

Telepon rumah dan validasi operator, angka dalam kata/terbilang, jam dan zona waktu, kalender Hijriah/Jawa, CLI.
