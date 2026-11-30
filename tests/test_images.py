import io

import pytest
from PIL import Image

from unmark.images import MAX_BYTES, inspect_image, safe_name
from unmark.models import UnmarkError


@pytest.mark.parametrize("fmt,ext", [("JPEG", ".jpg"), ("PNG", ".png")])
def test_formats_and_orientation(image_bytes, fmt, ext):
    info = inspect_image(image_bytes(fmt, 6), "foto" + ext)
    assert (info.width, info.height, info.orientation) == (48, 80, 6)
    assert info.icc_hash


@pytest.mark.parametrize("data,name,code", [(b"", "a.jpg", "EMPTY_FILE"), (b"bad", "a.jpg", "CORRUPT"),
                                          (b"bad", "a.gif", "FORMAT"), (b"x" * (MAX_BYTES + 1), "a.jpg", "TOO_LARGE")])
def test_bad_files(data, name, code):
    with pytest.raises(UnmarkError) as exc:
        inspect_image(data, name)
    assert exc.value.code == code


def test_extension_spoof(image_bytes):
    with pytest.raises(UnmarkError, match="Ekstensi"):
        inspect_image(image_bytes("PNG"), "fake.jpg")


def test_exact_upload_limit_is_allowed(image_bytes):
    data = image_bytes()
    padded = data + b"\x00" * (MAX_BYTES - len(data))
    assert inspect_image(padded, "boundary.jpg").size == MAX_BYTES


def test_resolution_limit_is_enforced(image_bytes, monkeypatch):
    monkeypatch.setattr("unmark.images.MAX_PIXELS", 100)
    with pytest.raises(UnmarkError) as exc:
        inspect_image(image_bytes(), "big.jpg")
    assert exc.value.code == "PIXELS"


def test_animated_png_rejected():
    out = io.BytesIO()
    Image.new("RGB", (5, 5), "red").save(out, format="PNG", save_all=True, append_images=[Image.new("RGB", (5, 5), "blue")])
    with pytest.raises(UnmarkError) as exc:
        inspect_image(out.getvalue(), "a.png")
    assert exc.value.code == "ANIMATED"


@pytest.mark.parametrize("name", [r"C:\photos\..\CON.jpg", "../../a; $(echo test).png", "foto 李 : * ?.jpg", ".jpg"])
def test_filename_stays_a_filename(name):
    cleaned = safe_name(name)
    assert not any(c in cleaned for c in '/\\<>:"|?*')
    assert cleaned.split(".")[0].upper() != "CON"
