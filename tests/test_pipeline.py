import hashlib
import threading
import time
import uuid

import pytest

from conftest import await_job
from unmark.controller import JobManager
from unmark.models import Cancelled, Status, UnmarkError

URI = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"


@pytest.mark.parametrize("fmt,ext", [("JPEG", ".jpg"), ("PNG", ".png")])
@pytest.mark.parametrize("orientation", [1, 6])
def test_real_exiftool_roundtrip(tmp_path, tool, image_bytes, fmt, ext, orientation):
    source = tmp_path / ("foto 李 ;$()" + ext)
    source.write_bytes(image_bytes(fmt, orientation))
    tool.run(["-overwrite_original", f"-XMP-iptcExt:DigitalSourceType={URI}", "-XMP-xmp:CreatorTool=ComfyUI demo",
              "-XMP-dc:Rights=Copyright fixture", "-XMP-dc:Creator=Fixture owner", str(source)])
    before = source.read_bytes()
    manager = JobManager(tmp_path / "jobs", tool)
    try:
        job = manager.create("owner", before, source.name)
        inspected = await_job(manager, "owner", job)
        assert inspected.status == Status.REVIEW, (inspected.status, inspected.error)
        assert len(inspected.supported) == 2
        manager.start_processing("owner", job)
        result = await_job(manager, "owner", job)
        assert result.status == Status.COMPLETE, (result.status, result.error, result.verification)
        assert result.verification.safe
        output = manager.download("owner", job)
        assert output != before
        assert hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(before).digest()
        file = tmp_path / ("result" + ext)
        file.write_bytes(output)
        metadata = tool.inspect(file)
        assert "XMP-iptcExt:DigitalSourceType" not in metadata
        assert "XMP-xmp:CreatorTool" not in metadata
        assert metadata["XMP-dc:Rights"] == "Copyright fixture"
        assert "Fixture owner" in str(metadata["XMP-dc:Creator"])
        assert "clean" in result.output_name
    finally:
        manager.close()


def test_clean_file_no_empty_job(tmp_path, tool, image_bytes):
    manager = JobManager(tmp_path / "jobs", tool)
    try:
        job = manager.create("a", image_bytes(), "foto.jpg")
        assert await_job(manager, "a", job).status == Status.NO_MARKERS
        with pytest.raises(UnmarkError):
            manager.start_processing("a", job)
        with pytest.raises(UnmarkError):
            manager.download("a", job)
        with pytest.raises(UnmarkError) as exc:
            manager.get("b", job)
        assert exc.value.code == "EXPIRED"
    finally:
        manager.close()


class SlowTool:
    def version(self):
        return "test"

    def inspect(self, path, cancel):
        while not cancel.wait(.01):
            pass
        raise Cancelled()


def test_cancel_and_duplicate_guard(tmp_path, image_bytes):
    manager = JobManager(tmp_path / "jobs", SlowTool())
    try:
        job = manager.create("a", image_bytes(), "a.jpg")
        with pytest.raises(UnmarkError) as exc:
            manager.create("a", image_bytes(), "b.jpg")
        assert exc.value.code == "BUSY"
        manager.cancel("a", job)
        assert await_job(manager, "a", job).status == Status.CANCELLED
        assert not any(manager.root.rglob("result*"))
        manager.discard("a", job)
        assert not (manager.root / job).exists()
    finally:
        manager.close()


def test_expired_and_unknown_directories(tmp_path, tool, image_bytes):
    root = tmp_path / "jobs"
    manager = JobManager(root, tool, ttl=100)
    try:
        job = manager.create("a", image_bytes(), "a.jpg")
        await_job(manager, "a", job)
        foreign = root / "not-an-unmark-job"
        foreign.mkdir()
        (foreign / "keep.txt").write_text("keep")
        manager._records[job].touched = time.time() - 200
        manager.sweep()
        assert not (root / job).exists()
        assert (foreign / "keep.txt").exists()
    finally:
        manager.close()


def test_dependency_failure_is_actionable(tmp_path, image_bytes):
    from unmark.exiftool import ExifTool
    manager = JobManager(tmp_path / "jobs", ExifTool(tmp_path / "missing.exe"))
    try:
        job = manager.create("a", image_bytes(), "a.jpg")
        result = await_job(manager, "a", job)
        assert result.status == Status.FAILED
        assert result.error_code == "DEPENDENCY"
    finally:
        manager.close()
