from __future__ import annotations

import atexit
import base64
import html
import json
import uuid
from pathlib import Path

import streamlit as st

from unmark.controller import JobManager
from unmark.exiftool import ROOT, find_exiftool
from unmark.images import preview_bytes
from unmark.models import ACTIVE, Snapshot, Status, UnmarkError

st.set_page_config(page_title="Unmark — Story File Studio", page_icon=str(ROOT / "assets" / "mark.svg"),
                   layout="wide", initial_sidebar_state="collapsed")


@st.cache_resource
def manager() -> JobManager:
    service = JobManager()
    atexit.register(service.close)
    return service


def text(value) -> str:
    return html.escape(str(value), quote=True)


def icon(name: str, size: int = 20) -> str:
    paths = {"lock": '<rect x="4" y="10" width="16" height="12" rx="1"/><path d="M7 10V7a5 5 0 0 1 10 0v3M12 15v3"/>',
             "shield": '<path d="m12 2 9 4v6c0 5-6 9-9 11-3-2-9-6-9-11V6Z"/><path d="m7 12 4 4 6-7"/>',
             "file": '<path d="M5 2h9l6 6v14H5ZM14 2v6h6"/>',
             "check": '<path d="m3 12 6 6L21 5"/>',
             "info": '<circle cx="12" cy="12" r="10"/><path d="M12 10v7M12 6v1"/>'}
    color = {"file": "#BD422D", "check": "#295C45", "info": "#735128"}.get(name, "#62665C")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[name]}</svg>'
    encoded = base64.b64encode(svg.encode()).decode()
    return f'<img class="vector-icon" alt="" aria-hidden="true" width="{size}" height="{size}" src="data:image/svg+xml;base64,{encoded}">'


def heading(kicker: str, title: str, description: str = "", success: bool = False):
    st.html(f'<div class="intro"><p class="eyebrow {"green" if success else ""}">{text(kicker)}</p>'
            f'<h1>{text(title)}</h1>{f"<p class=lead>{text(description)}</p>" if description else ""}</div>')


@st.dialog("Cara kerja Unmark", width="small")
def help_dialog():
    st.markdown("### Dari foto ke salinan.")
    st.markdown("**01 — Pilih foto.** Gunakan JPG atau PNG, maksimal 20 MB dan 40 megapiksel.")
    st.markdown("**02 — Periksa dan proses.** Lihat metadata yang terdeteksi, kemudian buat salinan.")
    st.markdown("**03 — Unduh dan coba.** Simpan hasilnya, lalu uji saat diunggah ke Story.")
    st.caption("Proses berjalan di perangkat ini. Penghapusan metadata tidak memastikan label Instagram hilang.")
    if st.button("Mengerti", key="help_close", width="stretch"):
        st.rerun()


@st.dialog("Detail metadata", width="medium")
def details_dialog(snapshot: Snapshot):
    st.caption("Hanya penanda dalam registry yang diproses. Nama aplikasi umum tidak dianggap sebagai bukti AI.")
    for detection in snapshot.detections:
        st.markdown(f"### {detection.title}")
        st.write(detection.description)
        st.write(detection.reason)
        st.caption("Dapat diproses" if detection.supported else "Belum didukung — akan dipertahankan")
        st.json(detection.evidence, expanded=False)
    st.caption(f"Pemeriksaan menggunakan ExifTool {snapshot.exiftool_version}.")
    if st.button("Tutup detail", key="details_close", width="stretch"):
        st.rerun()


st.html(f'<style>{(ROOT / "assets" / "app.css").read_text(encoding="utf-8")}</style>')
if "owner" not in st.session_state:
    st.session_state.owner = uuid.uuid4().hex
    st.session_state.epoch = 0
    st.session_state.job = None
    st.session_state.preview = None
    st.session_state.upload_identity = None

service = manager()
owner = st.session_state.owner

with st.container(key="topbar"):
    branding, actions = st.columns([4, 1], vertical_alignment="center")
    with branding:
        st.html('<a class="wordmark" href="#main" aria-label="Unmark, menuju konten utama"><span class="brand-mark" aria-hidden="true"></span>unmark<span class="brand-dot">.</span></a>')
    with actions:
        if st.button("Cara kerja", key="help", type="tertiary", width="stretch"):
            help_dialog()


def reset():
    if st.session_state.job:
        try:
            service.discard(owner, st.session_state.job)
        except UnmarkError as error:
            if error.code != "EXPIRED":
                st.error(error.message)
                return
    st.session_state.job = None
    st.session_state.preview = None
    st.session_state.upload_identity = None
    st.session_state.epoch += 1
    st.rerun()


def show_steps(current: int):
    labels = ["Pilih foto", "Periksa & proses", "Unduh"]
    parts = []
    for i, label in enumerate(labels, 1):
        parts.append(f'<li class="{"done" if i < current else "active" if i == current else ""}"'
                     f'{" aria-current=step" if i == current else ""}><span>{i:02}</span><strong>{label}</strong></li>')
    st.html('<nav aria-label="Tahap pekerjaan"><ol class="steps">' + "".join(parts) + '</ol></nav><div id="main"></div>')


def show_preview(snapshot: Snapshot | None):
    with st.container(key="photo_stage"):
        if snapshot and snapshot.info:
            info = snapshot.info
            if st.session_state.preview is None:
                st.session_state.preview = preview_bytes(service.input_bytes(owner, snapshot.id))
            image_src = "data:image/jpeg;base64," + base64.b64encode(st.session_state.preview).decode()
            name = snapshot.output_name or info.name
            st.html(f'<section class="photo-workspace loaded" aria-label="Pratinjau foto"><div class="photo-label"><span>FOTO STORY</span><span>PRATINJAU</span></div><div class="preview-image"><img src="{image_src}" alt="Pratinjau {text(info.name)}"></div><div class="file-label"><strong>{text(name)}</strong><span>{info.width} × {info.height} px · {info.format} · {info.size / 1_000_000:.2f} MB</span></div></section>')
        else:
            image_src = "data:image/svg+xml;base64," + base64.b64encode((ROOT / "assets" / "poster.svg").read_bytes()).decode()
            st.html(f'<section class="photo-workspace example" aria-label="Contoh foto"><div class="photo-label"><span>CONTOH FOTO</span><span>9:16</span></div><div class="preview-image"><img src="{image_src}" alt="Contoh ilustrasi perbukitan untuk Story"></div><div class="file-label"><strong>Fotomu akan tampil di sini.</strong></div></section>')


def upload_view():
    with st.container(key="workspace"):
        left, right = st.columns([1.08, 1], gap="large")
        with left:
            heading("FOTO STORY / JPG + PNG", "Siapkan fotomu\nuntuk Story.",
                    "Periksa jejak AI di file, buat salinan baru, lalu lihat hasilnya sebelum kamu unggah.")
            uploaded = st.file_uploader("Tambahkan foto untuk diperiksa.", type=["jpg", "jpeg", "png"],
                                        accept_multiple_files=False, key=f"upload_{st.session_state.epoch}",
                                        help="Maksimal 20.000.000 byte dan 40 megapiksel. File tidak dikirim ke server eksternal.")
            st.html(f'<p class="quiet-note">{icon("lock")}<span>Tanpa unggah file ke server eksternal.</span></p>')
            st.caption("Pilih foto → periksa → unduh salinan")
            if uploaded is not None:
                identity = getattr(uploaded, "file_id", None) or (uploaded.name, uploaded.size)
                if identity != st.session_state.upload_identity:
                    st.session_state.upload_identity = identity
                    try:
                        st.session_state.job = service.create(owner, uploaded.getvalue(), uploaded.name)
                        st.rerun()
                    except UnmarkError as error:
                        st.error(error.message)
        with right:
            show_preview(None)


def detection_rows(snapshot):
    for detection in snapshot.detections:
        st.html(f'<div class="detection-row"><span class="row-icon">{icon("file")}</span><div>'
                f'<h3>{text(detection.title)}</h3><p>{text(detection.description)}</p>'
                f'{"<span class=unsupported>Belum didukung — tidak akan dihapus</span>" if not detection.supported else ""}</div></div>')


def review_view(snapshot: Snapshot):
    if snapshot.status in {Status.FAILED, Status.CANCELLED} and not snapshot.info:
        heading("FOTO BELUM SIAP", "Pilih foto lain.")
        st.error(snapshot.error or "File tidak dapat dibaca.")
        if st.button("Pilih ulang", key="invalid_reset", type="primary"):
            reset()
        return
    with st.container(key="workspace"):
        image_col, content = st.columns([1, 1.08], gap="large")
        with image_col:
            show_preview(snapshot)
            if st.button("Ganti foto", key="replace", type="tertiary", icon=":material/arrow_back:"):
                reset()
        with content:
            count = len(snapshot.detections)
            if snapshot.status == Status.NO_MARKERS:
                heading("PEMERIKSAAN SELESAI", "Tidak ada penanda\nterdeteksi.")
                st.info("Tidak ada metadata relevan dalam registry yang perlu diproses. Ini bukan kepastian bahwa Instagram tidak memberi label.")
            elif snapshot.status == Status.UNSUPPORTED:
                heading("PEMERIKSAAN SELESAI", "Penanda ini belum\ndapat diproses.")
                detection_rows(snapshot)
            else:
                heading("HASIL PEMERIKSAAN", f"{count} kelompok penanda\nditemukan.",
                        "Informasi yang didukung akan dihapus dari salinan. Orientasi, warna, dan tampilan akan diperiksa ulang.")
                detection_rows(snapshot)
            if snapshot.detections and st.button("Lihat detail teknis", key="details", type="tertiary", icon=":material/info:"):
                details_dialog(snapshot)
            if snapshot.error:
                (st.warning if snapshot.status == Status.CANCELLED else st.error)(snapshot.error)
            if snapshot.supported:
                unsupported = [d for d in snapshot.detections if not d.supported]
                if unsupported:
                    st.warning("Sebagian penanda belum didukung dan akan tetap berada di file. Lihat detail sebelum melanjutkan.")
                if st.button("Hapus penanda & buat salinan", key="process", type="primary", width="stretch", icon=":material/arrow_forward:"):
                    try:
                        service.start_processing(owner, snapshot.id)
                        st.rerun()
                    except UnmarkError as error:
                        st.error(error.message)
            elif st.button("Proses foto lain", key="no_markers_reset", type="primary", width="stretch"):
                reset()
            st.html(f'<p class="notice">{icon("info")}<span>Label Info AI di Instagram perlu diuji setelah unggah.</span></p>')


def progress_view(snapshot):
    with st.container(key="workspace"):
        image_col, content = st.columns([1, 1.08], gap="large")
        with image_col:
            if snapshot.info:
                show_preview(snapshot)
        with content:
            heading("MEMBUAT SALINAN" if snapshot.status in {Status.PROCESSING, Status.VERIFYING} else "MEMERIKSA FOTO",
                    "Sedikit lagi.\nFile sedang diperiksa.", "File asli tetap utuh. Status di bawah mengikuti tahap pekerjaan sebenarnya.")
            with st.status(snapshot.stage, expanded=True, state="running"):
                st.write("Foto divalidasi → metadata dibaca → salinan diproses → hasil diverifikasi")
            st.caption("Tidak menggunakan persentase perkiraan.")
            if st.button("Batalkan", key="cancel", type="tertiary", icon=":material/arrow_back:",
                         disabled=snapshot.stage == "Membatalkan pekerjaan"):
                service.cancel(owner, snapshot.id)
                st.rerun()


def result_view(snapshot):
    with st.container(key="workspace"):
        image_col, content = st.columns([1, 1.08], gap="large")
        with image_col:
            show_preview(snapshot)
        with content:
            complete = snapshot.status == Status.COMPLETE
            heading("SALINAN SIAP" if complete else "HASIL PARSIAL", "File siap\nuntuk dicoba." if complete else "Sebagian penanda\nmasih tersisa.", success=complete)
            check = snapshot.verification
            removed = len(check.removed)
            if complete:
                st.success(f"{removed} kelompok penanda terpilih sudah dihapus dan integritas gambar lolos pemeriksaan.")
            else:
                st.warning("Penghapusan belum lengkap. Tampilan gambar lolos verifikasi, tetapi sebagian penanda masih ada.")
            rows = []
            for detection in snapshot.detections:
                removed_rule = detection.rule in check.removed
                # Verification also tracks surviving raw target tags.
                if any(tag in check.remaining for tag in detection.delete_tags):
                    removed_rule = False
                rows.append(f'<div class="comparison"><span>{text(detection.title)}</span><strong class="{"green" if removed_rule else ""}">{"Dihapus" if removed_rule else "Tersisa"}</strong></div>')
            st.html('<p class="eyebrow muted">PERUBAHAN PADA FILE</p>' + "".join(rows) + '<div class="comparison"><span>Dimensi & tampilan</span><strong>Tetap</strong></div>')
            try:
                result = service.download(owner, snapshot.id)
                st.download_button("Unduh salinan" if complete else "Unduh hasil parsial", result,
                                   file_name=snapshot.output_name, mime=snapshot.info.mime,
                                   key="download", type="primary", width="stretch", on_click="ignore", icon=":material/download:")
            except (UnmarkError, OSError) as error:
                st.error(error.message if isinstance(error, UnmarkError) else "Hasil tidak lagi tersedia. Proses ulang foto.")
            if st.button("Proses foto lain", key="another", type="tertiary", icon=":material/arrow_back:"):
                reset()
            st.html(f'<p class="notice">{icon("info")}<span>Label Instagram belum diuji setelah unggah.</span></p>')
            with st.expander("Hasil verifikasi file"):
                for label, passed in [("Hash sumber tetap", check.source_unchanged), ("Piksel gambar tetap", check.pixels_equal),
                                      ("Orientasi tampilan tetap", check.orientation_equal and check.display_equal),
                                      ("Profil warna tetap", check.icc_equal), ("Metadata lain tetap", check.preserved_metadata)]:
                    st.write(f"{'Lolos' if passed else 'Gagal'} — {label}")
                st.caption(f"ExifTool {snapshot.exiftool_version} · {snapshot.elapsed:.2f} detik sejak pekerjaan dibuat")


polling = False
if st.session_state.job:
    try:
        polling = service.get(owner, st.session_state.job).status in ACTIVE
    except (UnmarkError, OSError):
        pass


@st.fragment(run_every=0.5 if polling else None)
def workspace():
    snapshot = None
    if st.session_state.job:
        try:
            snapshot = service.get(owner, st.session_state.job)
        except (UnmarkError, OSError):
            st.warning("Sesi hasil sudah berakhir. Pilih foto untuk memulai kembali.")
            st.session_state.job = None
            st.session_state.preview = None
            st.session_state.upload_identity = None
            st.session_state.epoch += 1
    if polling and (snapshot is None or snapshot.status not in ACTIVE):
        # Stop scheduled reruns after work ends; idle views don't prolong leases
        # or keep replacing controls while the user reads/navigates with a key.
        st.rerun()
    current = 3 if snapshot and snapshot.status in {Status.COMPLETE, Status.PARTIAL} else 2 if snapshot else 1
    show_steps(current)
    if not find_exiftool():
        st.error("ExifTool belum tersedia. Jalankan setup.ps1 di folder proyek, kemudian muat ulang aplikasi.")
        return
    try:
        if snapshot is None:
            upload_view()
        elif snapshot.status in ACTIVE:
            progress_view(snapshot)
        elif snapshot.status in {Status.COMPLETE, Status.PARTIAL}:
            result_view(snapshot)
        else:
            review_view(snapshot)
    except (UnmarkError, OSError) as error:
        st.error(error.message if isinstance(error, UnmarkError) else "File sesi tidak tersedia. Pilih ulang foto.")
        if st.button("Mulai ulang", key="recover"):
            st.session_state.job = None
            st.session_state.preview = None
            st.rerun()


workspace()
st.html(f'<footer>{icon("shield")}<span>File asli tetap utuh. Proses dilakukan pada salinan.</span><span class="footer-brand">unmark / studio</span></footer>')
