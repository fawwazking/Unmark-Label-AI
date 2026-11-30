import threading
import time

import pytest
from PIL import Image

from conftest import await_job
from unmark.controller import JobManager
from unmark.exiftool import ExifTool
from unmark.models import Status, UnmarkError

URI = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"


def tagged(tmp_path, tool, image_bytes):
    file = tmp_path / "tagged.jpg"
    file.write_bytes(image_bytes())
    tool.run(["-overwrite_original", f"-XMP-iptcExt:DigitalSourceType={URI}", str(file)])
    return file.read_bytes()


class NoDeletion:
    def __init__(self, real): self.real = real
    def version(self): return self.real.version()
    def inspect(self, *args): return self.real.inspect(*args)
    def delete(self, path, tags, cancel): pass


class DamagingDeletion(NoDeletion):
    def delete(self, path, tags, cancel):
        self.real.delete(path, tags, cancel)
        Image.new("RGB", (48, 80), "black").save(path)


class CancellableDeletion(NoDeletion):
    def delete(self, path, tags, cancel):
        from unmark.models import Cancelled
        while not cancel.wait(.01):
            pass
        raise Cancelled()


def test_cancel_processing_removes_partial_and_blocks_double_start(tmp_path, tool, image_bytes):
    manager = JobManager(tmp_path / "jobs", CancellableDeletion(tool))
    try:
        original = tagged(tmp_path, tool, image_bytes)
        job = manager.create("owner", original, "a.jpg")
        await_job(manager, "owner", job)
        manager.start_processing("owner", job)
        with pytest.raises(UnmarkError) as exc:
            manager.start_processing("owner", job)
        assert exc.value.code == "BUSY"
        manager.cancel("owner", job)
        snapshot = await_job(manager, "owner", job)
        assert snapshot.status == Status.CANCELLED
        assert manager.input_bytes("owner", job) == original
        assert not any(manager.root.rglob("working*"))
        assert not any(manager.root.rglob("result*"))
    finally:
        manager.close()


def test_cleanup_cannot_delete_outside_owned_root(tmp_path, tool):
    manager = JobManager(tmp_path / "jobs", tool)
    outside = tmp_path / ("a" * 32)
    outside.mkdir()
    (outside / "keep.txt").write_text("keep")
    try:
        with pytest.raises(UnmarkError):
            manager._delete(outside)
        assert (outside / "keep.txt").read_text() == "keep"
    finally:
        manager.close()


@pytest.mark.parametrize("wrapper,status", [(NoDeletion, Status.PARTIAL), (DamagingDeletion, Status.FAILED)])
def test_verify_not_exit_code(tmp_path, tool, image_bytes, wrapper, status):
    manager = JobManager(tmp_path / "jobs", wrapper(tool))
    try:
        job = manager.create("owner", tagged(tmp_path, tool, image_bytes), "a.jpg")
        await_job(manager, "owner", job)
        manager.start_processing("owner", job)
        result = await_job(manager, "owner", job)
        assert result.status == status
        if status == Status.PARTIAL:
            assert result.verification.remaining
            assert manager.download("owner", job)
        else:
            assert result.error_code == "INTEGRITY"
            with pytest.raises(UnmarkError): manager.download("owner", job)
            assert not any(manager.root.rglob("working*"))
    finally:
        manager.close()


def test_real_subprocess_timeout(tool):
    timed = ExifTool(tool.executable, timeout=0)
    with pytest.raises(UnmarkError) as exc:
        timed.run(["-ver"])
    assert exc.value.code == "TIMEOUT"


def test_two_sessions_are_isolated(tmp_path, tool, image_bytes):
    manager = JobManager(tmp_path / "jobs", tool)
    try:
        a = manager.create("a", image_bytes(), "same.jpg")
        b = manager.create("b", image_bytes(), "same.jpg")
        await_job(manager, "a", a)
        await_job(manager, "b", b)
        assert a != b
        with pytest.raises(UnmarkError): manager.input_bytes("a", b)
        manager.discard("a", a)
        assert manager.input_bytes("b", b)
    finally:
        manager.close()
