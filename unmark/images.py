from __future__ import annotations

import hashlib
import io
import re
import unicodedata
import warnings
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from .models import ImageInfo, UnmarkError

MAX_BYTES = 20_000_000
MAX_PIXELS = 40_000_000
Image.MAX_IMAGE_PIXELS = MAX_PIXELS


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_name(name: str) -> str:
    # Strip both path separators even when testing Windows names on another OS.
    name = unicodedata.normalize("NFC", name.replace("\\", "/").rsplit("/", 1)[-1])
    name = re.sub(r'[\x00-\x1f<>:"/\\|?*]', "_", name).strip(" .")
    stem, ext = Path(name).stem[:100].strip(" ."), Path(name).suffix.lower()
    if not stem or stem.upper() in {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(1, 10)], *[f"LPT{i}" for i in range(1, 10)]}:
        stem = "foto"
    return stem + ext


def inspect_image(data: bytes, filename: str) -> ImageInfo:
    if not data:
        raise UnmarkError("EMPTY_FILE", "File kosong. Pilih foto JPG atau PNG.")
    if len(data) > MAX_BYTES:
        raise UnmarkError("TOO_LARGE", "Ukuran foto melebihi 20 MB (20.000.000 byte).")
    name = safe_name(filename)
    ext = Path(name).suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png"}:
        raise UnmarkError("FORMAT", "Format belum didukung. Gunakan JPG atau PNG.")
    expected = "PNG" if ext == ".png" else "JPEG"
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as probe:
                if probe.format != expected:
                    raise UnmarkError("MISMATCH", "Ekstensi tidak cocok dengan isi gambar. Gunakan file JPG/PNG asli.")
                if getattr(probe, "n_frames", 1) != 1:
                    raise UnmarkError("ANIMATED", "Gambar animasi belum didukung. Pilih foto satu frame.")
                if probe.width * probe.height > MAX_PIXELS:
                    raise UnmarkError("PIXELS", "Resolusi foto melebihi batas aman 40 megapiksel.")
                probe.verify()
            with Image.open(io.BytesIO(data)) as im:
                im.load()
                orientation = int(im.getexif().get(274, 1))
                display = ImageOps.exif_transpose(im).convert("RGBA")
                return ImageInfo(
                    name=name, format=expected, extension=ext,
                    mime="image/png" if expected == "PNG" else "image/jpeg",
                    size=len(data), width=im.width, height=im.height, sha256=sha(data),
                    pixel_hash=sha(im.mode.encode() + im.tobytes()),
                    visual_hash=sha(str(display.size).encode() + display.tobytes()),
                    orientation=orientation, icc_hash=sha(im.info.get("icc_profile", b"")),
                )
    except UnmarkError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise UnmarkError("PIXELS", "Resolusi foto terlalu besar untuk diproses dengan aman.") from None
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError, TypeError):
        raise UnmarkError("CORRUPT", "Foto tidak dapat dibaca atau rusak. Pilih file lain.") from None


def preview_bytes(data: bytes) -> bytes:
    with Image.open(io.BytesIO(data)) as im:
        preview = ImageOps.exif_transpose(im).convert("RGB")
        preview.thumbnail((1200, 1600))
        out = io.BytesIO()
        preview.save(out, format="JPEG", quality=90)
        return out.getvalue()
