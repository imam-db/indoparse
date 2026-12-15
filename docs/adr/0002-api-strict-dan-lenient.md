# 0002. API strict dan lenient lewat argumen `strict`

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

Data yang dibersihkan sering ribuan sel, dan sebagian memang tidak terbaca. Ada dua cara pakai yang sama sahnya: membersihkan kolom sambil membiarkan sel gagal menjadi kosong (mis. `df["harga"].map(parse_rupiah)`), dan memvalidasi input satu per satu sehingga kegagalan harus terlihat jelas.

## Keputusan

- Setiap parser punya argumen keyword-only `strict: bool = False`.
  - `strict=False` (bawaan, lenient): nilai tidak terbaca → `None`. Tidak pernah melempar untuk input apa pun.
  - `strict=True`: nilai tidak terbaca → `IndoParseError`.
- `IndoParseError` turunan `ValueError`, membawa `value` (input asli) dan `kind` (`number`, `rupiah`, `date`, `phone`).
- **Nilai kosong** (`None`, string kosong/spasi, NaN untuk angka) → `None` di kedua mode: kosong berarti data tidak ada, bukan data salah.
- **Opsi yang tidak dikenal** (`style="eu"`) selalu melempar `ValueError`, karena itu kesalahan program, bukan kesalahan data.
- Hasil angka `int` bila bulat, `float` bila ada pecahan (dihitung lewat `Decimal`).

## Pilihan lain yang ditimbang

- **Dua fungsi per format** (`parse_date` dan `try_parse_date`): API dua kali lebih besar. Ditolak.
- **Selalu melempar**, pengguna membungkus dengan `try`: merepotkan untuk `map` di kolom. Ditolak.
- **Mengembalikan objek hasil** (`Result(value, error)`): kaya informasi tapi tidak lazim di Python. Ditolak.
- **Selalu mengembalikan `Decimal`**: paling tepat untuk uang, tapi kurang praktis untuk pandas dan perhitungan biasa. Ditolak untuk v0.1; bisa ditambah sebagai opsi nanti tanpa merusak API.

## Akibat

- Type hint setiap parser selalu `... | None`, juga di mode strict (karena nilai kosong).
- Property test memastikan kedua mode konsisten: untuk teks tidak kosong, strict melempar tepat ketika lenient memberi `None`.
