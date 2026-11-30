# Fixture metadata

`C.jpg`, `CA.jpg`, dan `sample1.png` berasal dari repositori upstream Content Authenticity Initiative:

- https://github.com/contentauth/c2pa-rs/tree/main/sdk/tests/fixtures
- Sumber mentah: `https://raw.githubusercontent.com/contentauth/c2pa-rs/main/sdk/tests/fixtures/<nama-file>`.
- Proyek upstream menggunakan lisensi MIT atau Apache-2.0; lihat lisensi upstream untuk ketentuan dan pemberitahuan atribusi.

Fixture digunakan untuk pengujian pembacaan metadata, bukan sebagai konten pemasaran atau contoh karya pengguna. Metadata kredit di dalam gambar tidak dihapus pada alur aplikasi yang mendeteksi informasi dilindungi.

`test_c2pa.py` membuat container assertion sintetis tanpa tanda tangan pada gambar yang dihasilkan sendiri. Fixture ini menguji parsing, penghapusan blok, dan integritas; bukan verifikasi keaslian Content Credentials.
