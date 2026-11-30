# Unmark

**Story File Studio — periksa jejak AI, proses salinan, dan verifikasi hasilnya.**

Aplikasi lokal Windows untuk memeriksa dan menghapus penanda metadata AI yang didukung pada foto JPG/PNG sebelum diunggah ke Instagram Story. File asli tetap utuh; hasil tersedia setelah pemeriksaan ulang.

**Windows x64 · Python 3.14 · Streamlit · ExifTool · Pillow**

![Halaman awal Unmark dengan tombol upload dan pratinjau Story](docs/screenshots/studio.png)

## Fitur

- Pemeriksaan metadata dengan ringkasan temuan dan detail teknis.
- Pemrosesan terarah berdasarkan registry, bukan penghapusan seluruh EXIF/XMP/IPTC.
- Salinan terpisah; sumber tidak ditimpa atau di-encode ulang.
- Verifikasi hash sumber, piksel, dimensi, orientasi, profil ICC, dan metadata non-target.
- Status lengkap, parsial, tidak ada penanda, belum didukung, gagal, dan dibatalkan.
- Pemrosesan lokal tanpa internet setelah setup.
- UI responsif dengan navigasi keyboard dan reduced motion.

> Penghapusan metadata tidak menjamin label **Info AI** Instagram hilang pada semua file. Verifikasi file dan hasil pelabelan Instagram adalah dua hal yang diuji secara terpisah. Unmark tidak meminta login atau mengunggah foto ke Instagram.

## Tampilan aplikasi

Screenshot di bawah diambil dari aplikasi yang berjalan, menggunakan foto demo sintetis yang tersedia dalam proyek.

### Periksa metadata

Lihat jenis penanda, informasi file, dan rencana pemrosesan sebelum membuat salinan.

![Hasil pemeriksaan metadata dan tindakan membuat salinan](docs/screenshots/review.png)

### Hasil verifikasi

Unduh salinan setelah integritas gambar dan perubahan metadata diperiksa ulang.

![Hasil pemrosesan, ringkasan perubahan, dan tombol unduh Unmark](docs/screenshots/result.png)

<details>
<summary><strong>Lihat tampilan mobile</strong></summary>

<br>
<img src="docs/screenshots/mobile.png" width="375" alt="Tampilan mobile Unmark dengan pratinjau ringkas, hasil verifikasi, dan tombol unduh">

</details>

## Mulai cepat

### Prasyarat

- Windows 64-bit.
- Python **3.14.x**; environment pengembangan menggunakan Python 3.14.8.
- Git untuk clone repository, atau unduh ZIP dari GitHub.
- Koneksi internet untuk setup pertama.

### 1. Clone repository

```powershell
git clone https://github.com/fawwazking/Unmark-Label-AI.git
cd Unmark-Label-AI
```

### 2. Siapkan dependency

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

Setup membuat `.venv`, memasang dependency dari lockfile, dan mengunduh ExifTool 13.64 portable ke `.tools`. Checksum ZIP ExifTool diverifikasi sebelum diekstrak. Tidak perlu mengubah paket Python global.

### 3. Jalankan

Klik dua kali **Start Unmark.cmd**, atau gunakan terminal:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

Buka **[http://127.0.0.1:8501](http://127.0.0.1:8501)** di browser. Tekan `Ctrl+C` pada terminal aplikasi untuk berhenti.

Execution policy pada perintah di atas hanya berlaku untuk proses tersebut, bukan perubahan permanen pada sistem.

## Cara memakai

1. **Pilih foto:** JPG/JPEG atau PNG satu frame, maksimal **20.000.000 byte** dan **40 megapiksel**.
2. **Periksa dan proses:** baca temuan atau buka detail teknis, lalu klik **Hapus penanda & buat salinan**.
3. **Unduh:** simpan file `<nama>_clean.<ekstensi>` setelah verifikasi selesai.

Jika tidak ada penanda yang dikenali, aplikasi tidak menjalankan proses kosong. Penanda yang belum didukung dijelaskan sebelum proses. Hasil parsial dibedakan dari hasil lengkap.

Foto sintetis untuk mencoba alur tersedia di [`demo/`](demo/).

## Dukungan metadata

| Penanda | Kondisi pemrosesan |
| --- | --- |
| `XMP-iptcExt:DigitalSourceType` | URI sumber AI cocok dengan registry IPTC yang didukung. |
| `XMP-xmp:CreatorTool` / `IFD0:Software` | Nama generator cocok dengan allowlist dan disertai bukti sumber AI. Nama aplikasi umum saja tidak cukup. |
| C2PA / JUMBF | Ada penanda AI yang dikenali dan blok tidak memuat informasi kredit/hak yang dilindungi. |
| Parameter generasi PNG | Pola yang dikenali ditampilkan; penghapusan tag ini belum diaktifkan. |

Orientasi, profil warna, kredit, dan metadata non-target diperiksa kembali. Credentials yang belum aman untuk dihapus ditampilkan sebagai **belum didukung**.

Unmark tidak memverifikasi tanda tangan kriptografis C2PA. Temuan metadata bukan penilaian keaslian klaimnya. Video, batch, logo pada piksel, watermark tak terlihat, dan perubahan label pada Story yang sudah tayang belum didukung.

Lihat [capability matrix dan catatan implementasi](docs/IMPLEMENTATION.md).

## Privasi dan file kerja

- Layanan hanya mendengarkan pada `127.0.0.1:8501`, bukan seluruh jaringan lokal.
- Foto diproses di perangkat host tanpa login atau upload ke layanan eksternal.
- `.unmark/jobs/<id-acak>/` terisolasi per pekerjaan dan sesi.
- File sementara dibersihkan saat mengganti foto, membatalkan pekerjaan, atau kedaluwarsa setelah 60 menit tanpa aktivitas pada pekerjaan tersebut.
- Salinan yang sudah disimpan pengguna tidak dihapus oleh cleanup.
- Log lokal berisi ID pekerjaan, waktu, status, kode error, dan versi ExifTool; bukan isi foto atau dump metadata lengkap.
- Font Inter tersedia lokal dan telemetri penggunaan Streamlit dinonaktifkan.

Folder `.venv`, `.tools`, `.unmark`, hasil QA, serta file environment lokal diabaikan Git.

## Pengembangan dan pengujian

```powershell
# Pasang dependency QA:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Dev

.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\create_demo.py

# Jalankan aplikasi terlebih dahulu. Memerlukan Edge/Chrome yang terpasang:
.\.venv\Scripts\python.exe scripts\browser_qa.py

# Buat ulang screenshot README dari fixture demo:
.\.venv\Scripts\python.exe scripts\capture_screenshots.py

# Benchmark PNG sintetis:
.\.venv\Scripts\python.exe scripts\benchmark.py
```

QA build awal mencatat **39 pengujian lolos**, mencakup JPG/PNG, orientasi, ICC, kredit pencipta, C2PA sintetis, validasi file, pembatalan, timeout, hasil parsial, kegagalan integritas, dan isolasi sesi.

Pengujian browser meliputi unggah sampai unduh, dialog, file tanpa penanda, file rusak, layar 375/768/1024/1440 px, zoom 200%, dan pemeriksaan request eksternal. Bukti QA ditulis ke `test-results/`, yang tidak masuk Git.

Pengujian label Instagram secara terkontrol dan uji kegunaan manusia tetap terpisah dari QA lokal. Worksheet eksperimen tersedia di [`docs/INSTAGRAM-TEST.csv`](docs/INSTAGRAM-TEST.csv).

## Struktur proyek

```text
app.py                     UI Streamlit
unmark/
  controller.py            Worker, state, pembatalan, isolasi, dan cleanup
  exiftool.py              Subprocess ExifTool, UTF-8, dan timeout
  images.py                Validasi, fingerprint, dan pratinjau
  registry.py              Deteksi serta rencana perubahan metadata
  models.py                Model data dan status
assets/                    CSS dan aset visual
static/                    Font Inter dan lisensinya
demo/                      Foto sintetis untuk mencoba aplikasi
docs/                      Dokumentasi dan screenshot README
scripts/                   Setup, fixture, screenshot, QA, dan benchmark
tests/                     Unit dan integrasi
PRD.md                     Persyaratan produk
requirements.lock          Dependency runtime yang dipin
setup.ps1                  Setup environment lokal
start.ps1                  Menjalankan layanan loopback
Start Unmark.cmd           Launcher Windows
```

## Dependency dan atribusi

Menggunakan [Streamlit](https://streamlit.io/), [ExifTool](https://exiftool.org/), [Pillow](https://python-pillow.org/), dan font [Inter](https://rsms.me/inter/). Dependency mengikuti lisensi masing-masing; lisensi font disertakan di `static/`.

Fixture Content Credentials berasal dari [contentauth/c2pa-rs](https://github.com/contentauth/c2pa-rs). Sumber serta pemberitahuan lisensinya tersedia di [`tests/fixtures/`](tests/fixtures/).
