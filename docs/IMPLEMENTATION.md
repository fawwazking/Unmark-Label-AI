# Implementasi MVP Unmark

## Teknologi dan keputusan

- Python, Streamlit 1.67.0, Pillow 13.0.0, ExifTool 13.64.
- Dependency runtime dipin dalam `requirements.lock`; dependency QA terpisah di `requirements-dev.txt`.
- Worker menggunakan thread pool dan snapshot yang dilindungi lock. Worker tidak mengakses state Streamlit.
- Subprocess ExifTool menggunakan argumen UTF-8 melalui stdin, `shell=False`, config pengguna dinonaktifkan, batas waktu 30 detik, dan jendela proses disembunyikan di Windows.
- Native file chooser, dialog, tombol, dan unduhan Streamlit dipertahankan untuk perilaku keyboard. CSS memakai warna dan tata letak Redesign 02.
- UI tidak menunjukkan persentase progres buatan. Polling otomatis hanya aktif selama pekerjaan berlangsung.
- Nama input internal selalu dikendalikan aplikasi; nama pengguna hanya dipakai untuk identitas tampilan dan nama unduhan yang disanitasi.
- Output kerja dipindahkan menjadi hasil final hanya setelah verifikasi; file sumber tidak pernah menjadi target penghapusan tag.

## Capability matrix awal

| Keluarga | Kondisi | JPG | PNG | Verifikasi |
| --- | --- | --- | --- | --- |
| XMP IPTC DigitalSourceType | URI `trainedAlgorithmicMedia`, `compositeWithTrainedAlgorithmicMedia`, atau `compositeSynthetic` dari vocabulary IPTC | Didukung | Didukung | Baca/hapus/baca ulang dengan ExifTool aktual; piksel, ICC, orientasi, kredit tetap |
| Nama generator | CreatorTool/Software dalam allowlist dan ada bukti URI sumber AI | Didukung | Didukung bila tag tersebut tersedia | Penghapusan tag spesifik; bukan seluruh namespace |
| C2PA/JUMBF | Ada container, URI AI dikenali, tidak ada kredit/hak yang dilindungi | Didukung | Didukung | Uji container sintetis tanpa tanda tangan pada kedua format; penghapusan blok dan integritas |
| C2PA/JUMBF dengan Author/Rights | Ada informasi yang perlu dilindungi | Tidak dihapus | Tidak dihapus | Fixture sintetis dan fixture upstream dengan Author dibaca sebagai tidak didukung |
| C2PA/JUMBF tanpa bukti AI yang dikenali | Keberadaan credentials saja | Tidak dihapus | Tidak dihapus | Ditampilkan sebagai temuan yang belum dapat dipastikan |
| PNG Parameters | Pola parameter generasi yang dikenali | Tidak berlaku | Deteksi saja | Penghapusan belum diaktifkan |
| Software umum, EXIF/XMP biasa | Tidak disertai bukti sumber AI | Tidak dianggap penanda AI | Tidak dianggap penanda AI | Uji false-positive untuk Photoshop dan nama alat saja |

ExifTool mengekspor sebagian assertion C2PA melalui namespace `JSON`/`CBOR`. Registry hanya menyertakannya jika container JUMBF/C2PA benar-benar ada, sehingga JSON umum pada PNG tidak diperlakukan sebagai credentials.

Penghapusan C2PA menghapus seluruh blok kredensial terkait, bukan mengedit klaim atau membuat tanda tangan baru. Aplikasi ini belum memvalidasi tanda tangan, rantai sertifikat, atau truthfulness isi klaim. Fixture sintetis menguji mekanisme metadata dan integritas; jangan menyebutnya kredensial bertanda tangan yang valid.

## Proteksi

- Exif orientation, ICC, piksel gambar, dan tampilan setelah orientasi dibandingkan.
- Metadata non-target pada keluarga XMP, IPTC, EXIF, GPS, ICC, Photoshop, dan PNG diperiksa kembali. Field teknis serialisasi yang tidak bermakna bagi konten dikecualikan secara eksplisit.
- C2PA yang mengandung nama author atau field hak/kredit tidak diproses otomatis.
- ID sesi dan pekerjaan acak; endpoint layanan job menolak owner yang berbeda.
- Pembersihan rekursif hanya diizinkan untuk anak langsung root kerja dengan nama UUID heksadesimal; symlink ditolak.

## Selisih desain dan hal yang belum dibuktikan

- File chooser menggunakan widget native Streamlit, bukan tombol upload custom dari mockup.
- Label pemrosesan menggunakan jumlah kelompok nyata, bukan angka contoh “dua”.
- Foto asli dan salinan memiliki tampilan sama; pratinjau dibuat dari input untuk menghindari re-encode file hasil.
- Desain mobile menggunakan pratinjau ringkas; ilustrasi contoh tidak ditampilkan di layar kecil agar tindakan utama tetap mudah dicapai.
- Instalasi ini memakai layanan loopback; membuka lewat ponsel lain belum menjadi fitur jaringan.
- Uji kegunaan dengan lima pengguna belum dilakukan.
- Pengujian unggahan Instagram belum dilakukan. Tidak ada persentase keberhasilan menghilangkan label yang dapat diklaim.
- UI tidak menyediakan pilihan tag lanjutan; rencana dibuat dari registry terbatas sebagaimana PRD.

## Melanjutkan pengembangan

Tambahkan fixture dan aturan ke registry hanya jika jalur baca/hapus/verifikasi telah dibuktikan. Jangan memperluas menjadi penghapusan seluruh namespace untuk mengejar hasil label. Untuk eksperimen Instagram, gunakan worksheet `docs/INSTAGRAM-TEST.csv` dan isi hasil asli/salinan secara manual.
