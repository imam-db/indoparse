# 0003. Lisensi MIT

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

indoparse dimaksudkan sebagai library publik yang mudah dipakai siapa saja, termasuk di proyek komersial dan di dalam Excel Validator sendiri. Pemilik proyek ingin beban perawatan dan urusan hukum seminimal mungkin.

## Keputusan

Kode dirilis di bawah **lisensi MIT** (`LICENSE`), dicantumkan di `pyproject.toml` sebagai `license = "MIT"`.

## Pilihan lain yang ditimbang

- **Apache-2.0**: ada klausul paten eksplisit, tapi teks lebih panjang dan perlu file `NOTICE`; risiko paten untuk parser teks sangat kecil. Ditolak.
- **GPL/LGPL**: mewajibkan turunan ikut terbuka, menghalangi pemakaian di proyek tertutup (termasuk produk pemilik sendiri). Ditolak.
- **Tanpa lisensi**: secara hukum orang lain tidak boleh memakai. Ditolak.

## Akibat

- Siapa pun boleh memakai, mengubah, dan menjual ulang, asalkan menyertakan pemberitahuan hak cipta dan lisensi.
- Tidak ada jaminan apa pun; sejalan dengan ekspektasi perawatan best-effort.
- Mengganti lisensi nanti hanya berlaku untuk versi baru; versi yang sudah rilis tetap MIT.
