# Dokumentasi indoparse

## Peta dokumen

| Dokumen | Isi |
| --- | --- |
| [`../README.md`](../README.md) | Pengenalan dan contoh pemakaian (Inggris lalu Indonesia) |
| [`../CHANGELOG.md`](../CHANGELOG.md) | **Apa** yang berubah, per perubahan; yang terbaru di atas |
| [`adr/`](adr/README.md) | **Kenapa** keputusan besar diambil (teknologi, API, lisensi) |
| [`specs/`](specs/) | Rincian teknis fitur: tujuan, desain, tes, kriteria selesai. Ditulis sebelum implementasi |
| [`roadmap.md`](roadmap.md) | Rencana dan status fitur |
| [`rilis.md`](rilis.md) | Langkah merilis versi baru ke PyPI |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Cara melapor bug, meminta format baru, dan mengirim pull request (dua bahasa); formulir issue di `.github/ISSUE_TEMPLATE/` |
| [`../CLAUDE.md`](../CLAUDE.md) | Aturan kerja untuk asisten AI di repo ini |

## Alur kerja

1. Fitur menengah ke atas: tulis spesifikasi di `specs/`, minta persetujuan, catat di `roadmap.md`.
2. Keputusan yang sulit diubah: tulis ADR baru dari `adr/templat.md`.
3. Implementasi dengan tes (tabel kasus `pytest` dan property test `hypothesis`).
4. Sebelum commit: `uv run pytest`, `uv run ruff check`, `uv run ruff format --check`.
5. Setiap commit yang mengubah sesuatu memperbarui `CHANGELOG.md` di commit yang sama.

## Asal aturan

Aturan v0.1 diangkat dari Excel Validator (backend Go, repo privat): `parsenumber.go` dan `numbers_id.go` (angka dan rupiah), `dates_id.go` dan `datereader.go` (tanggal), `normalizephone.go` (nomor HP). Kasus dari tes Go-nya ikut di `tests/`.
