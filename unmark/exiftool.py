from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

from .models import Cancelled, UnmarkError

ROOT = Path(__file__).resolve().parent.parent


def find_exiftool() -> Path | None:
    if configured := os.environ.get("UNMARK_EXIFTOOL"):
        candidate = Path(configured).expanduser()
        return candidate.resolve() if candidate.is_file() else None
    portable = ROOT / ".tools" / "exiftool"
    if portable.is_dir():
        for candidate in sorted(portable.rglob("exiftool.exe")):
            if candidate.is_file():
                return candidate.resolve()
    located = shutil.which("exiftool")
    return Path(located).resolve() if located else None


class ExifTool:
    def __init__(self, executable: Path | None = None, timeout: float = 30):
        self.executable = executable or find_exiftool()
        self.timeout = timeout
        self._version: str | None = None

    def run(self, args: list[str], cancel: threading.Event | None = None) -> str:
        if cancel and cancel.is_set():
            raise Cancelled()
        if not self.executable or not self.executable.is_file():
            raise UnmarkError("DEPENDENCY", "ExifTool belum tersedia. Jalankan setup.ps1 atau atur UNMARK_EXIFTOOL.")
        try:
            if any("\n" in arg or "\r" in arg for arg in args):
                raise UnmarkError("ARGUMENT", "Argumen metadata tidak valid.")
            # UTF-8 argument stream avoids the Windows command-line codepage and
            # preserves filenames with Unicode, spaces, and shell metacharacters.
            payload = ("\n".join(args) + "\n").encode("utf-8")
            environment = os.environ.copy()
            environment.update({"LC_ALL": "C", "LC_CTYPE": "C", "LANG": "C"})
            proc = subprocess.Popen(
                [str(self.executable), "-config", "", "-charset", "filename=utf8", "-@", "-"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False, env=environment,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except OSError:
            raise UnmarkError("DEPENDENCY", "ExifTool tidak dapat dijalankan. Periksa instalasi dependency.") from None
        start = time.monotonic()
        sent = False
        try:
            while True:
                if cancel and cancel.is_set():
                    raise Cancelled()
                if time.monotonic() - start > self.timeout:
                    raise UnmarkError("TIMEOUT", "ExifTool melewati batas waktu 30 detik. Coba foto lain.")
                try:
                    stdin_data = payload if not sent else None
                    sent = True
                    stdout, stderr = proc.communicate(input=stdin_data, timeout=0.1)
                    break
                except subprocess.TimeoutExpired:
                    continue
            if cancel and cancel.is_set():
                raise Cancelled()
            if proc.returncode != 0:
                raise UnmarkError("EXIFTOOL", "ExifTool gagal membaca atau memproses file. Sumber tidak diubah.")
            # Warnings about unsupported tags must not be mistaken for success;
            # verification, not the process return code, determines the result.
            return stdout.decode("utf-8", errors="replace")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()

    def version(self) -> str:
        if self._version is None:
            self._version = self.run(["-ver"]).strip()
        return self._version

    def inspect(self, path: Path, cancel: threading.Event | None = None) -> dict:
        raw = self.run(["-j", "-G1", "-s", "-n", "-struct", "-u", "-all", "-JUMBF:all", str(path.resolve())], cancel)
        try:
            parsed = json.loads(raw)
            if not isinstance(parsed, list) or not parsed or not isinstance(parsed[0], dict):
                raise ValueError()
            result = parsed[0]
            if any(k.rsplit(":", 1)[-1] == "Error" for k in result):
                raise ValueError()
            return result
        except (ValueError, TypeError):
            raise UnmarkError("METADATA", "Hasil pemeriksaan metadata tidak valid. File belum diproses.") from None

    def delete(self, path: Path, tags: tuple[str, ...], cancel: threading.Event) -> None:
        # Tags come only from the registry, never from an uploaded filename/value.
        if not tags:
            raise UnmarkError("NO_PLAN", "Tidak ada penanda yang didukung untuk diproses.")
        self.run(["-overwrite_original", "-P", *[f"-{tag}=" for tag in tags], str(path.resolve())], cancel)
