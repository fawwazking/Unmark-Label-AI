from __future__ import annotations

import copy
import hashlib
import hmac
import json
import logging
import os
import re
import shutil
import threading
import time
import uuid
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from .exiftool import ExifTool, ROOT
from .images import inspect_image
from .models import ACTIVE, Cancelled, Snapshot, Status, UnmarkError, Verification
from .registry import detect, metadata_preserved, plan_tags


@dataclass
class _Record:
    owner: str
    folder: Path
    snapshot: Snapshot
    cancel: threading.Event = field(default_factory=threading.Event)
    future: Future | None = None
    touched: float = field(default_factory=time.time)
    last_lease_write: float = 0


class JobManager:
    def __init__(self, root: Path | None = None, tool: ExifTool | None = None, ttl: float = 3600):
        self.root = (root or ROOT / ".unmark" / "jobs").resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.tool = tool or ExifTool()
        self.ttl = ttl
        self._lock = threading.RLock()
        self._records: dict[str, _Record] = {}
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="unmark")
        self._stop = threading.Event()
        self._logger = logging.getLogger(f"unmark.jobs.{uuid.uuid4().hex}")
        self._logger.setLevel(logging.INFO)
        self._logger.propagate = False
        handler = logging.FileHandler(self.root.parent / "events.jsonl", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(message)s"))
        self._logger.addHandler(handler)
        self.sweep()
        self._janitor = threading.Thread(target=self._maintain, name="unmark-cleanup", daemon=True)
        self._janitor.start()

    def _maintain(self):
        while not self._stop.wait(60):
            self.sweep()

    def _log(self, rec: _Record):
        s = rec.snapshot
        self._logger.info(json.dumps({"job_id": s.id, "time": time.time(), "state": s.status,
                                      "error_code": s.error_code, "elapsed_seconds": round(s.elapsed, 3),
                                      "exiftool": s.exiftool_version}))

    def _owned(self, owner: str, job_id: str) -> _Record:
        record = self._records.get(job_id)
        if record is None or not hmac.compare_digest(record.owner, owner):
            raise UnmarkError("EXPIRED", "Sesi hasil sudah berakhir. Pilih fotomu untuk memulai kembali.")
        return record

    def _touch(self, rec: _Record):
        rec.touched = time.time()
        if rec.touched - rec.last_lease_write > 10:
            (rec.folder / "lease").touch()
            rec.last_lease_write = rec.touched

    def _update(self, rec: _Record, **values):
        with self._lock:
            for key, value in values.items():
                setattr(rec.snapshot, key, value)
            rec.snapshot.updated_at = time.time()
            rec.snapshot.elapsed = rec.snapshot.updated_at - rec.snapshot.created_at
            self._touch(rec)

    def create(self, owner: str, data: bytes, filename: str) -> str:
        with self._lock:
            if any(r.owner == owner and r.snapshot.status in ACTIVE for r in self._records.values()):
                raise UnmarkError("BUSY", "Tunggu atau batalkan pekerjaan yang sedang berjalan.")
            job_id = uuid.uuid4().hex
            folder = self.root / job_id
            folder.mkdir()
            now = time.time()
            rec = _Record(owner, folder, Snapshot(job_id, Status.VALIDATING, "Memeriksa foto", now, now))
            self._records[job_id] = rec
            self._touch(rec)
            rec.future = self._pool.submit(self._inspect, rec, data, filename)
            return job_id

    def _inspect(self, rec: _Record, data: bytes, filename: str):
        try:
            info = inspect_image(data, filename)
            if rec.cancel.is_set():
                raise Cancelled()
            source = rec.folder / ("input" + info.extension)
            source.write_bytes(data)
            self._update(rec, info=info, status=Status.INSPECTING, stage="Membaca metadata")
            version = self.tool.version()
            meta = self.tool.inspect(source, rec.cancel)
            detections = detect(meta, info.format)
            with self._lock:
                if rec.cancel.is_set():
                    raise Cancelled()
                status = Status.REVIEW if any(d.supported for d in detections) else Status.UNSUPPORTED if detections else Status.NO_MARKERS
                self._update(rec, status=status, stage="Pemeriksaan selesai", detections=detections,
                             metadata=meta, exiftool_version=version)
            self._log(rec)
        except Exception as error:
            self._fail(rec, error)

    def start_processing(self, owner: str, job_id: str):
        with self._lock:
            rec = self._owned(owner, job_id)
            if rec.snapshot.status in ACTIVE or (rec.future and not rec.future.done()):
                raise UnmarkError("BUSY", "Pekerjaan masih berjalan. Tidak ada proses ganda yang dibuat.")
            if rec.snapshot.info is None or not rec.snapshot.supported:
                raise UnmarkError("NO_PLAN", "Tidak ada perubahan yang didukung untuk diproses.")
            if rec.snapshot.status not in {Status.REVIEW, Status.CANCELLED, Status.FAILED}:
                raise UnmarkError("STATE", "Pekerjaan ini sudah selesai. Pilih foto lain untuk memulai kembali.")
            rec.cancel.clear()
            self._update(rec, status=Status.PROCESSING, stage="Membuat salinan", error=None, error_code=None,
                         verification=None, output_name=None)
            rec.future = self._pool.submit(self._process, rec)

    def _process(self, rec: _Record):
        partial: Path | None = None
        try:
            info = rec.snapshot.info
            assert info is not None
            source = rec.folder / ("input" + info.extension)
            partial = rec.folder / ("working" + info.extension)
            shutil.copyfile(source, partial)
            targets = plan_tags(rec.snapshot.detections)
            self._update(rec, stage="Menghapus metadata terpilih")
            self.tool.delete(partial, targets, rec.cancel)
            self._update(rec, status=Status.VERIFYING, stage="Memeriksa metadata dan tampilan")
            after_meta = self.tool.inspect(partial, rec.cancel)
            after_info = inspect_image(partial.read_bytes(), info.name)
            after_detection = detect(after_meta, info.format)
            before_rules = {d.rule for d in rec.snapshot.detections}
            after_rules = {d.rule for d in after_detection}
            # A dangling named AI CreatorTool remains a failed target even when
            # deletion of DigitalSourceType means the detector no longer groups it.
            remaining_targets = [tag for tag in targets if tag != "JUMBF:all" and tag in after_meta]
            if "JUMBF:all" in targets and any(k.startswith(("JUMBF:", "C2PA:")) for k in after_meta):
                remaining_targets.append("JUMBF:all")
            verification = Verification(
                source_unchanged=hashlib.sha256(source.read_bytes()).hexdigest() == info.sha256,
                pixels_equal=info.pixel_hash == after_info.pixel_hash,
                display_equal=info.visual_hash == after_info.visual_hash,
                dimensions_equal=(info.width, info.height) == (after_info.width, after_info.height),
                orientation_equal=info.orientation == after_info.orientation,
                icc_equal=info.icc_hash == after_info.icc_hash,
                preserved_metadata=metadata_preserved(rec.snapshot.metadata, after_meta, targets),
                removed=sorted(before_rules - after_rules),
                remaining=sorted(after_rules | set(remaining_targets)),
            )
            if not verification.safe:
                self._update(rec, verification=verification)
                raise UnmarkError("INTEGRITY", "Pemeriksaan integritas tidak lolos. Hasil tidak disediakan; file asli tetap utuh.")
            # Cancellation and publication share a lock: cancellation cannot be
            # acknowledged and then accidentally publish a result afterwards.
            with self._lock:
                if rec.cancel.is_set():
                    raise Cancelled()
                final = rec.folder / ("result" + info.extension)
                os.replace(partial, final)
                name = Path(info.name).stem + "_clean" + info.extension
                self._update(rec, verification=verification, output_name=name,
                             status=Status.PARTIAL if verification.remaining else Status.COMPLETE,
                             stage="Salinan siap" if not verification.remaining else "Salinan selesai sebagian")
            self._log(rec)
        except Exception as error:
            if partial:
                partial.unlink(missing_ok=True)
            self._fail(rec, error)

    def _fail(self, rec: _Record, error: Exception):
        known = error if isinstance(error, UnmarkError) else UnmarkError("INTERNAL", "Pekerjaan tidak dapat diselesaikan. File asli tidak diubah. Coba lagi atau pilih foto lain.")
        self._update(rec, status=Status.CANCELLED if isinstance(known, Cancelled) else Status.FAILED,
                     stage="Dibatalkan" if isinstance(known, Cancelled) else "Pekerjaan gagal",
                     error=known.message, error_code=known.code, output_name=None)
        self._log(rec)

    def cancel(self, owner: str, job_id: str):
        with self._lock:
            rec = self._owned(owner, job_id)
            if rec.snapshot.status in ACTIVE:
                rec.cancel.set()
                self._update(rec, stage="Membatalkan pekerjaan")

    def get(self, owner: str, job_id: str) -> Snapshot:
        with self._lock:
            rec = self._owned(owner, job_id)
            if rec.snapshot.status not in ACTIVE and time.time() - rec.touched > self.ttl:
                self._delete(rec.folder)
                del self._records[job_id]
                raise UnmarkError("EXPIRED", "Sesi hasil sudah berakhir. Pilih foto untuk memulai kembali.")
            self._touch(rec)
            return copy.deepcopy(rec.snapshot)

    def input_bytes(self, owner: str, job_id: str) -> bytes:
        with self._lock:
            rec = self._owned(owner, job_id)
            self._touch(rec)
            if rec.snapshot.info is None:
                raise UnmarkError("STATE", "Foto belum siap dibaca.")
            return (rec.folder / ("input" + rec.snapshot.info.extension)).read_bytes()

    def download(self, owner: str, job_id: str) -> bytes:
        with self._lock:
            # get also enforces expiration before returning bytes.
            snapshot = self.get(owner, job_id)
            rec = self._owned(owner, job_id)
            if snapshot.status not in {Status.COMPLETE, Status.PARTIAL} or not snapshot.verification or not snapshot.verification.safe:
                raise UnmarkError("STATE", "Hasil belum lolos verifikasi untuk diunduh.")
            return (rec.folder / ("result" + snapshot.info.extension)).read_bytes()

    def discard(self, owner: str, job_id: str):
        with self._lock:
            rec = self._owned(owner, job_id)
            if rec.snapshot.status in ACTIVE or (rec.future and not rec.future.done()):
                raise UnmarkError("BUSY", "Batalkan dan tunggu pekerjaan berhenti sebelum mengganti foto.")
            self._delete(rec.folder)
            del self._records[job_id]

    def _delete(self, folder: Path):
        # Recursive deletion is restricted to a direct, UUID-named child.
        if folder.is_symlink() or folder.resolve().parent != self.root or not re.fullmatch(r"[a-f0-9]{32}", folder.name):
            raise UnmarkError("PATH", "Direktori kerja tidak valid.")
        shutil.rmtree(folder, ignore_errors=False)

    def sweep(self):
        with self._lock:
            now = time.time()
            for job_id, rec in list(self._records.items()):
                if rec.snapshot.status not in ACTIVE and (not rec.future or rec.future.done()) and now - rec.touched > self.ttl:
                    self._delete(rec.folder)
                    del self._records[job_id]
            active_folders = {r.folder.name for r in self._records.values()}
            for folder in self.root.iterdir():
                if folder.name in active_folders or folder.is_symlink() or not folder.is_dir() or not re.fullmatch(r"[a-f0-9]{32}", folder.name):
                    continue
                lease = folder / "lease"
                if now - (lease if lease.exists() else folder).stat().st_mtime > self.ttl:
                    self._delete(folder)

    def close(self):
        self._stop.set()
        with self._lock:
            for rec in self._records.values():
                rec.cancel.set()
        self._pool.shutdown(wait=True, cancel_futures=True)
        for handler in self._logger.handlers[:]:
            handler.close()
            self._logger.removeHandler(handler)
