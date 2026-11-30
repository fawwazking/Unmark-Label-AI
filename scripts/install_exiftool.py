"""Explicit project setup only. Never imported by the running application."""
from pathlib import Path
import hashlib
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent.parent
VERSION = "13.64"
URL = f"https://downloads.sourceforge.net/project/exiftool/exiftool-{VERSION}_64.zip"
SHA256 = "72c29c44d1e860eebcaefa71692d979af9858fe9a6d7d791a5e7f1dac77804af"


def main():
    destination = ROOT / ".tools" / "exiftool"
    if destination.exists() and any(destination.rglob("exiftool.exe")):
        print("ExifTool portable sudah tersedia.")
        return
    request = urllib.request.Request(URL, headers={"User-Agent": "Unmark-Setup/0.1"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(50_000_001)
    if len(data) > 50_000_000 or hashlib.sha256(data).hexdigest() != SHA256:
        raise RuntimeError("Checksum paket ExifTool tidak cocok. Tidak memasang paket.")
    archive = ROOT / ".tools" / f"exiftool-{VERSION}_64.zip"
    archive.parent.mkdir(exist_ok=True)
    archive.write_bytes(data)
    with zipfile.ZipFile(archive) as package:
        for item in package.infolist():
            if not (destination / item.filename).resolve().is_relative_to(destination.resolve()):
                raise RuntimeError("Path tidak aman dalam arsip.")
        package.extractall(destination)
    for executable in destination.rglob("exiftool(-k).exe"):
        executable.rename(executable.with_name("exiftool.exe"))
    print(f"ExifTool {VERSION} terpasang secara lokal di .tools.")


if __name__ == "__main__":
    main()
