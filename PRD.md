# PRD — Unmark

| Atribut | Nilai |
| --- | --- |
| Produk | Unmark — Story File Studio |
| Versi dokumen | 0.1 |
| Tanggal | 1 Desember 2026 |
| Platform awal | Aplikasi lokal Windows, diakses melalui browser |
| Tahap | Perencanaan implementasi MVP |
| Acuan desain | Unmark / Redesign 02, dibuat di FigCraft |
| Folder proyek | `C:\ProjectWas\Tools Remove` |

## 1. Ringkasan produk

Unmark membantu pengguna memeriksa informasi asal AI pada foto, menghapus penanda metadata yang didukung dari sebuah salinan, lalu memeriksa ulang hasilnya sebelum foto diunggah ke Instagram Story.

Alur utama: **pilih foto → periksa dan proses → unduh salinan**.

Kebutuhan awal pengguna adalah menghilangkan label **Info AI** pada Instagram Story. Hipotesis produk adalah bahwa perubahan pada penanda metadata tertentu dapat memengaruhi pelabelan ketika file diunggah ulang. Hipotesis ini harus diuji; penghapusan metadata di file tidak membuktikan bahwa label Instagram akan hilang.

Produk membedakan dua hasil:

1. **Hasil lokal yang bisa diverifikasi:** metadata tertentu ditemukan atau tidak ditemukan pada file hasil.
2. **Hasil di Instagram:** label muncul atau tidak muncul setelah pengguna mengunggah hasil. Status ini belum diketahui sampai diuji secara manual.

Desain yang sudah dibuat merupakan prototipe dengan data contoh. Mesin pemeriksaan dan pemrosesan file belum diimplementasikan.

## 2. Masalah dan pengguna sasaran

### 2.1 Masalah

- Pengguna melihat label Info AI tetapi tidak mengetahui informasi apa yang terdapat pada file fotonya.
- Alat penghapus metadata umum tidak selalu menjelaskan perubahan, mempertahankan informasi penting, atau memeriksa ulang hasil.
- Klaim “metadata sudah dihapus” sering disamakan dengan “label Instagram pasti hilang”. Pengguna membutuhkan hasil yang dapat dibuktikan.

### 2.2 Pengguna utama

Kreator dan pengguna Instagram yang mengolah foto di komputer, ingin memeriksa penanda AI sebelum mengunggah Story, dan membutuhkan proses sederhana tanpa memahami standar metadata.

### 2.3 Pekerjaan yang ingin diselesaikan

> Ketika foto saya berpotensi mendapat label Info AI, saya ingin melihat penanda yang ada di file dan mencoba salinan dengan metadata yang diproses, agar saya dapat menilai hasilnya saat diunggah ke Story.

## 3. Tujuan dan ukuran keberhasilan

### 3.1 Tujuan MVP

- Memeriksa satu foto JPG atau PNG melalui aplikasi lokal.
- Menampilkan temuan beserta alasan suatu metadata dianggap relevan.
- Memproses penanda yang didukung tanpa menimpa file asli.
- Memverifikasi metadata hasil serta integritas tampilan gambar.
- Menghasilkan salinan yang bisa diunduh dengan laporan perubahan yang mudah dibaca.
- Menyediakan dasar pengujian manual pengaruh pemrosesan terhadap label Instagram.

### 3.2 Ukuran keberhasilan

| Area | Kriteria |
| --- | --- |
| Integritas sumber | Hash file sumber sebelum dan setelah pekerjaan sama pada seluruh fixture pengujian. |
| Penghapusan | Semua penanda yang dilaporkan berhasil dihapus memang tidak ditemukan pada pemeriksaan ulang. |
| Kejujuran status | Tidak ada kondisi gagal, parsial, atau belum teruji yang ditampilkan sebagai keberhasilan penuh. |
| Tampilan foto | Dimensi, orientasi tampilan, piksel gambar, dan profil warna yang diwajibkan tetap sesuai pada fixture yang didukung. |
| Usabilitas | Sedikitnya 4 dari 5 pengguna uji dapat menyelesaikan alur utama tanpa bantuan fasilitator. Target awal, belum merupakan hasil pengujian. |
| Kecepatan | Target awal: pemeriksaan dan pemrosesan masing-masing selesai dalam 10 detik untuk file hingga 20 MB pada mesin benchmark Windows yang spesifikasinya dicatat. Validasi target sebelum rilis. |
| Efektivitas di Instagram | Catat hasil sebelum/sesudah per sampel. Tidak menetapkan persentase keberhasilan sebelum eksperimen awal selesai. |

## 4. Cakupan

### 4.1 Termasuk MVP — P0

- Windows sebagai sistem operasi pertama.
- UI lokal melalui browser; layanan hanya mendengarkan di loopback.
- Satu foto per pekerjaan, format JPG/JPEG dan PNG, maksimal **20 MB desimal atau 20.000.000 byte**.
- Pemeriksaan metadata melalui ExifTool.
- Identifikasi penanda C2PA/JUMBF serta informasi XMP/IPTC yang relevan, sesuai registry dukungan yang telah diuji.
- Ringkasan temuan dalam bahasa Indonesia dan panel detail teknis.
- Pemrosesan pada salinan kerja; file asli tidak ditimpa.
- Verifikasi ulang, unduh hasil, batal proses, serta pemulihan dari error.
- Pesan khusus ketika tidak ada penanda atau ketika penghapusan tidak didukung.
- Layout desktop dan mobile web berdasarkan desain terbaru.

### 4.2 Setelah MVP — P1

- Penyempurnaan paket instalasi Windows.
- Pengaturan metadata tingkat lanjut jika dibutuhkan pengguna uji.
- Ekspor laporan pemeriksaan dalam JSON.
- Format foto tambahan yang lolos pengujian dukungan.
- Pengujian dan penyempurnaan penggunaan melalui perangkat selain komputer host.

### 4.3 Di luar MVP

- Video, audio, GIF animasi, batch processing, dan konversi format.
- Penghapusan logo/tulisan yang terlihat di dalam gambar.
- Penghapusan watermark tak terlihat yang tertanam pada piksel.
- Klasifikasi visual untuk menentukan apakah foto dibuat oleh AI.
- Login Instagram, unggah otomatis, dan perubahan terhadap Story yang sudah tayang.
- Hosting publik, akun pengguna, pembayaran, penyimpanan cloud, dan analitik jarak jauh.
- Jaminan bahwa label Info AI akan hilang.

## 5. Keputusan pengalaman pengguna

### 5.1 Arah visual

Mengikuti Unmark / Redesign 02 dan panduan skill UI UX Pro Max:

- Gaya **Minimalism & Swiss Style** dengan grid yang jelas dan dekorasi terbatas.
- Latar krem `#F5F3ED`, teks utama `#22251F`, aksen utama merah bata `#BD422D`.
- Font Inter; body utama mobile 16 px dengan line-height sekitar 1,5.
- Satu tindakan utama per layar; tombol utama setinggi 56 px.
- Navigasi atas menggantikan sidebar.
- Warna status selalu disertai teks atau ikon yang menjelaskan artinya.
- Detail C2PA/JUMBF/XMP/IPTC tersedia melalui tombol detail, bukan menjadi informasi utama yang harus dipahami pengguna.

### 5.2 Alur utama

#### Tahap 1 — Pilih foto

1. Pengguna memilih foto melalui tombol **Pilih foto** atau menyeret file pada desktop.
2. Aplikasi memvalidasi ukuran, tipe berkas sebenarnya, dan kemampuan membaca gambar.
3. Jika valid, aplikasi membuat area kerja sesi, membaca metadata, dan menampilkan hasil pemeriksaan.
4. Jika gagal, pilihan file lain tetap tersedia dan alasan kesalahan ditampilkan dekat input.

#### Tahap 2 — Periksa dan proses

1. Tampilkan pratinjau foto, nama file, ukuran, format, dan dimensi.
2. Tampilkan kelompok penanda yang ditemukan serta perubahan yang direncanakan.
3. Tombol **Lihat detail teknis** membuka nama tag/kelompok, nilai yang relevan, alasan temuan, dan dukungan pemrosesannya.
4. Tindakan utama **Hapus penanda & buat salinan** hanya aktif jika ada perubahan yang didukung.
5. Pemrosesan dan verifikasi berlangsung sebagai bagian dari tahap ini, bukan sebagai tahap navigasi tersendiri.
6. Tombol **Batalkan** menghentikan pekerjaan milik sesi dan membersihkan hasil yang belum final.

MVP menggunakan rencana pemrosesan otomatis dari registry penanda yang didukung. Checkbox pemilihan tag seperti pada desain awal tidak termasuk alur utama desain terbaru.

#### Tahap 3 — Unduh

1. Setelah verifikasi, tampilkan ringkasan perubahan dan kondisi integritas gambar.
2. Tampilkan tombol **Unduh salinan** serta tindakan sekunder **Proses foto lain**.
3. Nama keluaran mengikuti pola `<nama-asli>_clean.<ekstensi>`.
4. Jika nama bentrok, tambahkan nomor; jangan menimpa file milik pengguna.
5. Selalu pisahkan status verifikasi file dari pesan **Label Instagram belum diuji setelah unggah**.

### 5.3 Kondisi alternatif

| Kondisi | Perilaku |
| --- | --- |
| Tidak ada penanda terdeteksi | Jelaskan bahwa tidak ada metadata relevan yang ditemukan; tidak menjalankan pemrosesan kosong. Sediakan pilihan foto lain. |
| Hanya sebagian temuan didukung | Jelaskan temuan yang akan diproses dan yang akan tersisa sebelum pengguna memulai. |
| Verifikasi menemukan penanda tersisa | Tampilkan hasil parsial dan detail yang tersisa; jangan gunakan status berhasil penuh. |
| Integritas tampilan tidak sesuai | Jangan menyediakan hasil sebagai salinan yang berhasil. Pertahankan sumber dan tampilkan error verifikasi. |
| File rusak, terlalu besar, atau format salah | Tampilkan alasan spesifik dan tombol memilih ulang. |
| ExifTool tidak tersedia | Tampilkan petunjuk setup yang relevan; aplikasi tidak mencoba mengunduh atau memasang dependency diam-diam. |
| Dibatalkan atau timeout | Kembali ke hasil pemeriksaan yang masih valid, atau input file jika sesi sumber sudah tidak tersedia. |
| Sesi hasil kedaluwarsa | Jelaskan bahwa file harus diproses ulang; jangan memberikan tombol unduh yang rusak. |

## 6. Kebutuhan fungsional

| ID | Kebutuhan | Kriteria penerimaan |
| --- | --- | --- |
| FR-01 | Validasi input | File di atas batas, format tidak didukung, ekstensi palsu, dan gambar tidak terbaca ditolak sebelum pemrosesan metadata. |
| FR-02 | Pratinjau sesuai sumber | Pratinjau menghormati orientasi; dimensi dan identitas file berasal dari input sebenarnya. |
| FR-03 | Pemeriksaan metadata terstruktur | ExifTool menghasilkan data yang diparsing sebagai JSON; kegagalan proses atau parsing menghasilkan error yang jelas. |
| FR-04 | Registry penanda | Setiap temuan menyimpan ID aturan, keluarga metadata, tag/kelompok, alasan, dan dukungan penghapusannya. Tidak menyimpulkan asal AI hanya dari nama aplikasi atau keberadaan EXIF/XMP secara umum. |
| FR-05 | Rencana perubahan | Pemeriksaan menghasilkan daftar perubahan yang akan dilakukan dan informasi penting yang dipertahankan sebelum tombol proses diaktifkan. |
| FR-06 | Salinan sumber | Pemrosesan hanya berjalan pada file di direktori kerja sesi. Hash sumber tidak berubah. |
| FR-07 | Penghapusan terbatas | Hanya tag atau blok yang ditetapkan registry dan telah diuji yang dihapus. Menghapus seluruh XMP/IPTC/EXIF secara membabi buta tidak memenuhi kebutuhan. |
| FR-08 | Verifikasi metadata | Jalankan pemeriksaan ulang dengan aturan yang sama pada keluaran, lalu bandingkan temuan awal, target, dan sisa. |
| FR-09 | Verifikasi gambar | Bandingkan dimensi dan piksel terdekode, orientasi tampilan, serta keberadaan/nilai profil warna yang dilindungi. Tidak melakukan re-encode pada jalur MVP. |
| FR-10 | Klasifikasi hasil | Hasil pekerjaan adalah berhasil, parsial, gagal, atau dibatalkan dengan alasan yang dapat ditampilkan. |
| FR-11 | Unduh hasil | Unduhan hanya tersedia setelah verifikasi yang diperlukan selesai. MIME type, ekstensi, dan nama keluaran sesuai isi file. |
| FR-12 | Pembatalan | Hentikan hanya subprocess pekerjaan terkait, cegah publikasi hasil sementara, dan bersihkan file parsial. |
| FR-13 | Pencegahan proses ganda | Satu pekerjaan aktif per sesi; klik berulang tidak membuat pekerjaan atau keluaran ganda. |
| FR-14 | Bantuan dan detail | Bantuan serta detail teknis dapat dibuka/ditutup tanpa kehilangan file dan hasil pemeriksaan. |
| FR-15 | Pembersihan sesi | File sementara dibersihkan setelah pembatalan, penggantian file, dan kedaluwarsa sesi. Pembersihan tidak menghapus hasil yang sudah disimpan pengguna. |

### 6.1 Metadata yang dilindungi

- Orientasi gambar dan ICC/profile warna yang dibutuhkan untuk tampilan yang benar.
- Informasi hak cipta, lisensi, dan kredit pencipta yang tidak menjadi target penanda AI.
- Metadata lain yang tidak disebutkan dalam rencana perubahan.

Apabila penghapusan satu blok penanda juga akan menghilangkan informasi yang dilindungi di dalam blok yang sama, sistem harus menjelaskan dampaknya. Jika jalur pemrosesan aman belum tersedia, tandai kombinasi tersebut tidak didukung; jangan mengklaim informasi itu tetap dipertahankan.

Jumlah penanda pada ringkasan menghitung **kelompok temuan yang ditampilkan kepada pengguna**, bukan jumlah semua tag mentah. Detail teknis boleh menampilkan jumlah tag agar laporan tidak ambigu.

## 7. Kebutuhan nonfungsional

| ID | Area | Kebutuhan |
| --- | --- | --- |
| NFR-01 | Lokal dan privasi | Setelah dependency tersedia, pemeriksaan/pemrosesan tidak membutuhkan koneksi internet. File tidak dikirim ke layanan pihak ketiga. |
| NFR-02 | Batas akses | Server lokal mendengarkan pada `127.0.0.1`. Akses dari ponsel ke komputer host membutuhkan rancangan koneksi terpisah dan bukan kemampuan jaringan bawaan MVP. |
| NFR-03 | Eksekusi proses | Panggil executable dengan argumen terstruktur, tanpa interpolasi shell. Validasi path dan jangan menggunakan nama file pengguna sebagai perintah. |
| NFR-04 | Isolasi | Gunakan ID pekerjaan dan direktori sementara unik; sesi pengguna tidak saling membaca atau menimpa hasil. |
| NFR-05 | Ketahanan | Timeout awal per pemanggilan ExifTool 30 detik. Kegagalan subprocess, izin file, atau disk penuh tidak merusak sumber. |
| NFR-06 | Tampilan responsif | Periksa 375, 768, 1024, dan 1440 CSS px. Konten utama tidak membutuhkan scroll horizontal. |
| NFR-07 | Aksesibilitas | Target kontras teks biasa minimal 4,5:1; indikator kontrol bermakna minimal 3:1. Navigasi keyboard, fokus terlihat, dan alternatif tombol untuk drag tersedia. |
| NFR-08 | Teks dan gerak | Teks dapat membungkus pada zoom 200%; fokus tidak tertutup. Hormati reduced motion dan jangan mengandalkan animasi untuk menyampaikan status. |
| NFR-09 | Pelaporan progres | Angka progres harus berasal dari pekerjaan yang benar-benar terukur. Jika tidak dapat dihitung, gunakan status tahap tanpa persentase buatan. Angka 65% di desain adalah ilustrasi prototipe. |
| NFR-10 | Logging | Log lokal memuat ID pekerjaan, waktu, versi dependency, hasil, dan kode error; tidak memuat isi foto atau dump metadata lengkap secara default. |
| NFR-11 | Retensi | Target awal TTL file kerja 60 menit sejak aktivitas terakhir. Pengunduhan/pekerjaan aktif tidak boleh terputus oleh pembersihan. Bersihkan sisa kedaluwarsa saat startup berikutnya. |

Desain mobile adalah acuan tata letak mobile web. Itu tidak berarti mesin pemrosesan Python/ExifTool berjalan secara native pada ponsel.

## 8. Rancangan teknis awal

### 8.1 Stack

| Komponen | Pilihan MVP | Peran |
| --- | --- | --- |
| Bahasa utama | Python | Orkestrasi pekerjaan, validasi, perbandingan hasil, dan pengelolaan sesi. |
| UI | Streamlit | Antarmuka lokal untuk input foto, pemeriksaan, status, dan unduhan. |
| Mesin metadata | ExifTool | Membaca dan memproses metadata pada kombinasi format/tag yang sudah diuji. |
| Validasi gambar | Pillow | Validasi file, dimensi, orientasi, dan perbandingan piksel terdekode. |
| Penyimpanan | Filesystem lokal sementara | Input kerja, salinan sementara, keluaran final, dan laporan pekerjaan. |
| Video | FFmpeg/ffprobe, ditunda | Ditinjau kembali jika cakupan video dimulai. |

Versi dependency ditetapkan dan dikunci saat spike implementasi. Tidak membutuhkan database, FastAPI, atau frontend terpisah pada MVP pertama.

Streamlit dipilih untuk memvalidasi workflow lebih cepat. Desain FigCraft menjadi acuan visual dan perilaku; periksa keterbatasan styling, keyboard, modal, dan pembatalan pada spike UI. Jika ada kebutuhan penting yang tidak tercapai, catat selisihnya sebelum mempertimbangkan frontend terpisah.

### 8.2 Modul

```text
UI lokal
  └─ Job controller
      ├─ Input validator
      ├─ Metadata inspector → ExifTool
      ├─ Marker registry → Detection + Change plan
      ├─ Copy processor → ExifTool pada salinan
      ├─ Result verifier → ExifTool + Pillow
      └─ Session storage + cleanup
```

Pekerjaan yang berpotensi lama dijalankan di worker dengan lifecycle yang dikelola controller. UI mengirim permintaan dan membaca snapshot status; worker tidak memanipulasi state UI secara langsung.

### 8.3 State pekerjaan

```text
EMPTY → VALIDATING → INSPECTING → REVIEW_READY
REVIEW_READY → PROCESSING → VERIFYING → COMPLETE
                                      └→ PARTIAL
REVIEW_READY → NO_MARKERS / UNSUPPORTED
Tahap aktif → FAILED / CANCELLED
```

- `COMPLETE`: semua target dalam rencana berhasil diverifikasi dan pemeriksaan integritas lolos.
- `PARTIAL`: integritas lolos tetapi ada target yang tersisa; sisa harus disebutkan. Unduhan, bila disediakan, diberi penjelasan hasil parsial.
- `FAILED`: tidak ada hasil yang layak disajikan sebagai keluaran berhasil.
- Output sementara dipromosikan menjadi hasil final hanya setelah verifikasi; UI tidak membaca file setengah jadi.

### 8.4 Data minimum pekerjaan

| Objek | Field minimum |
| --- | --- |
| `Job` | ID, status, tahap, waktu mulai/selesai, cancel flag, error code. |
| `InputFile` | Nama tampilan, path kerja internal, format, ukuran byte, dimensi, hash sumber. |
| `Detection` | ID aturan, kelompok, nama tampilan, bukti tag, alasan, dukungan pemrosesan. |
| `ChangePlan` | Target yang dihapus, field yang dilindungi, dampak tambahan, batas dukungan. |
| `Verification` | Target terhapus, target tersisa, pemeriksaan piksel/dimensi/orientasi/profil, hash sumber sesudah. |
| `OutputFile` | Nama unduh, path internal, ukuran, MIME type, waktu kedaluwarsa. |

## 9. Validasi kelayakan dan pengujian

### 9.1 Spike sebelum implementasi penuh

1. Kumpulkan fixture JPG/PNG dengan penanda relevan, foto tanpa penanda, serta contoh orientasi dan profil warna berbeda.
2. Petakan kemampuan baca/hapus ExifTool per format dan keluarga metadata; keberadaan tag tidak otomatis berarti dapat dihapus dengan aman.
3. Buktikan perubahan metadata, integritas gambar, dan keutuhan sumber melalui pipeline kecil.
4. Uji flow Streamlit, pembatalan subprocess, unduhan, dan persistensi state saat rerun.
5. Bekukan registry awal berdasarkan kombinasi yang lolos. Kombinasi lain ditampilkan sebagai tidak didukung.

### 9.2 Kasus uji yang wajib tersedia

- JPG dan PNG normal; foto tanpa penanda; satu dan beberapa kelompok penanda.
- C2PA/JUMBF dan XMP/IPTC relevan, termasuk kombinasi yang tidak didukung.
- Ekstensi palsu, file rusak, gambar berukuran besar, file tepat batas, dan file melewati batas.
- EXIF orientation non-default; profil ICC; foto dengan kredit dan hak cipta.
- Nama file panjang, karakter Unicode, spasi, serta karakter yang berpotensi ditafsirkan shell.
- Metadata masih tersisa setelah proses; timeout; ExifTool gagal; disk tidak dapat ditulis.
- Batal proses, klik berulang, ganti foto, sesi kedaluwarsa, dan dua sesi yang berjalan bersamaan.
- Keyboard saja, fokus setelah dialog ditutup, zoom 200%, reduced motion, dan layout empat ukuran acuan.

### 9.3 Eksperimen Instagram

Eksperimen ini terpisah dari pengujian file lokal dan dijalankan dengan unggahan manual oleh pengguna.

Untuk setiap sampel, catat ID anonim, sumber/generator bila diketahui, format, temuan awal, perubahan, temuan sesudah, tanggal pengujian, versi aplikasi Instagram, pengaturan pelabelan saat unggah, serta hasil label pada file asli dan salinan.

Kendalikan pengaturan unggah sebisa mungkin dan catat perbedaannya. Sampel tunggal yang berhasil tidak cukup untuk menyatakan pendekatan berlaku umum. Hasil yang gagal atau tidak konsisten tetap disimpan sebagai bukti batas dukungan.

Tidak perlu menyimpan kredensial Instagram atau mengotomatisasi unggahan untuk eksperimen ini.

## 10. Tahapan implementasi

| Tahap | Keluaran | Syarat selesai |
| --- | --- | --- |
| A — Kelayakan | Pipeline file dan registry awal | Ada fixture dengan bukti penghapusan serta integritas; batas dukungan tercatat. |
| B — Mesin MVP | Inspector, processor, verifier, controller | Jalur berhasil, parsial, error, batal, dan cleanup lolos pengujian. |
| C — UI lokal | Tiga tahap sesuai desain terbaru | Alur utama dan kondisi alternatif dapat digunakan; tidak memakai data contoh pada hasil nyata. |
| D — QA produk | Pemeriksaan aksesibilitas, responsif, dan benchmark | Seluruh persyaratan P0 terverifikasi atau selisihnya tercatat dengan keputusan penanganan. |
| E — Uji Instagram | Catatan hasil sebelum/sesudah | Efektivitas dan batas pendekatan dijelaskan berdasarkan sampel nyata. |

Tidak menetapkan tanggal rilis sebelum spike A selesai.

## 11. Risiko dan keputusan terbuka

| Risiko / pertanyaan | Penanganan awal |
| --- | --- |
| Label dipicu mekanisme selain metadata yang diproses | Batasi klaim pada verifikasi file dan ukur hasil unggahan manual. |
| Penanda tidak didukung oleh format/versi alat tertentu | Capability matrix, versi dependency terkunci, dan status tidak didukung. |
| Penghapusan blok ikut menghapus informasi penting | Rencana perubahan eksplisit, metadata dilindungi, dan penolakan kombinasi yang belum aman. |
| UI Streamlit tidak memenuhi desain/interaksi penting | Spike UI; dokumentasikan selisih dan pilih penyesuaian terukur. |
| Rerun UI memulai pekerjaan ganda atau kehilangan hasil | Controller di luar lifecycle render, ID pekerjaan stabil, dan satu pekerjaan aktif per sesi. |
| Label Instagram berubah antar waktu atau versi | Simpan tanggal dan versi pengujian; evaluasi ulang klaim yang bergantung pada platform. |

Keputusan yang ditunda: daftar generator/fixture awal, capability matrix final, spesifikasi mesin benchmark, dan cara distribusi installer. Pengembangan spike tidak perlu menunggu seluruh keputusan distribusi selesai.

## 12. Kriteria selesai MVP

- [ ] Seluruh kebutuhan P0 memiliki bukti pengujian.
- [ ] File asli tidak berubah dan tidak tertimpa.
- [ ] Setiap status berhasil memiliki verifikasi metadata dan integritas gambar.
- [ ] Tidak ada penanda / tidak didukung / parsial / gagal / batal dapat dibedakan pengguna.
- [ ] Input, temuan, ringkasan, dan nama unduhan berasal dari file sebenarnya.
- [ ] Alur tiga tahap, detail, bantuan, pembatalan, serta pemilihan ulang bekerja.
- [ ] UI memenuhi pemeriksaan layout, keyboard, kontras, zoom, dan reduced motion yang relevan.
- [ ] File sementara terisolasi dan dibersihkan sesuai lifecycle.
- [ ] Proses lokal berjalan tanpa unggahan file atau analitik jarak jauh.
- [ ] Dokumentasi setup, versi dependency, batas format, serta batas klaim produk tersedia.
- [ ] Hasil eksperimen Instagram dilaporkan terpisah dari hasil pemeriksaan lokal, termasuk bila belum dilakukan.

## 13. Referensi

- [Meta — Our Approach to Labeling AI-Generated Content and Manipulated Media](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/): dasar pembedaan penanda industri dan pengungkapan pengguna.
- [Meta — Labeling AI-Generated Images on Facebook, Instagram and Threads](https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/): latar belakang metadata, watermark tak terlihat, dan batas pendeteksian.
- [ExifTool — Jpeg2000 / C2PA JUMBF metadata](https://exiftool.org/TagNames/Jpeg2000.html): acuan untuk memvalidasi kemampuan per format; bukan jaminan dukungan semua file.
- [Streamlit — Widget API](https://docs.streamlit.io/develop/api-reference/widgets): input dan unduhan pada UI MVP.
- [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill): panduan desain yang digunakan pada redesign.
- Acuan visual lokal: `Unmark-Redesign.figcraft`, `Unmark-Redesign-Desktop.png`, dan `Unmark-Redesign-Mobile.png` yang telah dibuat pada chat ini.

Referensi platform memberikan dasar hipotesis. Perilaku Instagram pada file nyata tetap membutuhkan eksperimen saat pengembangan.
