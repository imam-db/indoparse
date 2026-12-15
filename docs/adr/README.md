# Architecture Decision Records (ADR)

ADR mencatat **kenapa** keputusan yang sulit diubah diambil. Satu keputusan per file, `NNNN-judul.md`, memakai [`templat.md`](templat.md).

Aturan:
- ADR yang sudah **Diterima** tidak diubah isinya. Bila keputusan berubah, tulis ADR baru dan ubah status yang lama menjadi "Digantikan oleh NNNN".
- Nomor berurutan dan tidak dipakai ulang.

| No. | Judul | Status |
| --- | --- | --- |
| [0001](0001-python-tanpa-dependensi.md) | Python murni tanpa dependensi runtime | Diterima |
| [0002](0002-api-strict-dan-lenient.md) | API strict dan lenient lewat argumen `strict` | Diterima |
| [0003](0003-lisensi-mit.md) | Lisensi MIT | Diterima |
| [0004](0004-rilis-pypi-trusted-publishing.md) | Rilis ke PyPI lewat Trusted Publishing | Diterima |
| [0005](0005-hasil-nik-berupa-objek.md) | `parse_nik` mengembalikan objek `NIK` | Diterima |
