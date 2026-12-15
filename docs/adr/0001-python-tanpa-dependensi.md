# 0001. Python murni tanpa dependensi runtime

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

Logika membaca format Indonesia sudah teruji di backend Go Excel Validator (repo privat). Pengguna yang paling sering membersihkan data seperti ini adalah analis data dan developer yang bekerja di Python (pandas, notebook, skrip ETL). Pemilik proyek ingin repo publik yang berguna tapi tidak berat dirawat.

## Keputusan

- Library ditulis dalam **Python ≥ 3.10**, sebagai port aturan dari Excel Validator, bukan binding ke kode Go.
- **Nol dependensi runtime.** Hanya pustaka standar (`re`, `decimal`, `datetime`). Dependensi pengembangan (`pytest`, `hypothesis`, `ruff`) tidak ikut terpasang.
- API berupa **fungsi murni**: tanpa state global, tanpa I/O, tanpa bergantung pada locale sistem (nama bulan dibaca dengan tabel sendiri, bukan `strptime`).
- Dikelola dengan `uv`, build backend `hatchling`, tata letak `src/`, dan `py.typed`.

## Pilihan lain yang ditimbang

- **Membungkus kode Go** (cgo/WASM): satu sumber kebenaran, tapi instalasi jadi rumit dan wheel harus per platform. Ditolak.
- **Memakai `dateparser`/`babel`** untuk tanggal dan angka: cakupan bahasa luas, tapi dependensi besar, lambat, dan aturan Indonesia yang spesifik (`Agt`, `Rp7,5 jt`, hari di depan) tetap perlu ditulis sendiri. Ditolak.
- **Python 3.8/3.9**: sudah lewat masa dukungan; 3.10 memberi `X | Y` dan `match`. Ditolak.

## Akibat

- Pemasangan ringan dan aman untuk lingkungan apa pun; tidak ada konflik versi.
- Aturan di Go dan Python bisa menyimpang seiring waktu. Tes tabel di sini memuat kasus dari tes Go supaya perbedaan cepat terlihat bila Excel Validator berubah.
- Integrasi pandas, bila ada, harus menjadi *extra* opsional (lihat roadmap), bukan dependensi wajib.
