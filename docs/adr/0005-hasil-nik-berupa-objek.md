# 0005. `parse_nik` mengembalikan objek `NIK`

- **Status:** Diterima
- **Tanggal:** 2026-12-15

## Konteks

Semua parser v0.1 mengembalikan satu nilai (`int`, `float`, `date`, `str`). NIK berbeda: orang memeriksanya terutama untuk isi yang tertanam, yaitu wilayah, tanggal lahir, dan jenis kelamin, bukan hanya untuk tahu apakah bentuknya sah. Pemilik memutuskan `sex` bernilai `"male"`/`"female"` dan nama provinsi ikut dikembalikan ([spesifikasi v0.2](../specs/v0.2-nik.md), bagian 8).

## Keputusan

- `parse_nik` mengembalikan objek `NIK`, sebuah `@dataclass(frozen=True, slots=True)` dengan `nik`, `province_code`, `regency_code`, `district_code`, `province_name`, `birth_date`, `sex`, dan `serial`. `str(obj)` memberi 16 digitnya.
- Aturan strict/lenient tetap sama (ADR 0002): gagal → `None` atau `IndoParseError(kind="nik")`, kosong → `None`.
- `province_name` adalah nama provinsi **saat ini** untuk kodenya. Tabel kode → nama ada di `indoparse.nik.PROVINCES`, bersumber dari Kepmendagri kode wilayah 2022 dan pembaruan 2025.
- Input `float` ditolak karena Excel hanya menyimpan 15 digit angka penting.

## Pilihan lain yang ditimbang

- **Mengembalikan `str`** plus fungsi terpisah (`nik_birth_date`, `nik_sex`, `nik_province`): API membengkak dan NIK dibaca ulang di setiap fungsi. Ditolak.
- **`NamedTuple`**: bisa di-unpack, tapi urutan atribut jadi bagian API sehingga menambah atribut nanti merusak kode pengguna. Ditolak.
- **`dict`**: tanpa type hint per atribut dan mudah salah ketik kunci. Ditolak.

## Akibat

- Pola ini dipakai lagi bila ada format lain yang membawa isi (mis. kode pos dengan provinsinya).
- Menambah atribut baru di `NIK` tidak merusak kode pengguna; menghapus atau mengganti nama atribut adalah perubahan yang merusak (butuh versi mayor setelah 1.0).
- Tabel `PROVINCES` harus diperbarui bila ada provinsi baru, dan nama untuk kode lama Papua (91, 94) berbeda dari tempat NIK lama diterbitkan; hal ini dijelaskan di docstring dan README.
