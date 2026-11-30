import io
import time

import pytest
from PIL import Image, ImageCms

from unmark.exiftool import ExifTool
from unmark.models import ACTIVE


@pytest.fixture
def tool():
    instance = ExifTool()
    if instance.executable is None:
        pytest.skip("Jalankan setup.ps1 untuk menyediakan ExifTool integrasi.")
    return instance


@pytest.fixture
def image_bytes():
    def create(fmt="JPEG", orientation=1):
        image = Image.new("RGB", (48, 80), "#dfc8a9")
        image.putpixel((1, 1), (255, 0, 0))
        profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        exif = Image.Exif()
        exif[274] = orientation
        out = io.BytesIO()
        image.save(out, format=fmt, exif=exif, icc_profile=profile)
        return out.getvalue()
    return create


def await_job(manager, owner, job_id, timeout=20):
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        snapshot = manager.get(owner, job_id)
        if snapshot.status not in ACTIVE:
            # Worker can publish state immediately before returning its Future.
            future = manager._records[job_id].future
            if future:
                future.result(timeout=5)
            return snapshot
        time.sleep(.02)
    raise AssertionError("Job timeout")
