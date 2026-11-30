"""Container tests use synthetic unsigned assertions, not claims of authenticity."""
import json
import struct
import threading
import zlib
from pathlib import Path

import pytest

from conftest import await_job
from unmark.controller import JobManager
from unmark.models import Status
from unmark.registry import detect


def box(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload) + 8) + kind + payload


def jumbf(rights=False):
    def descriptor(uuid, label):
        return box(b"jumd", bytes.fromhex(uuid) + b"\x03" + label.encode() + b"\x00")
    assertion = {"actions": [{"action": "c2pa.created", "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"}]}
    if rights:
        assertion["copyright"] = "Protected fixture owner"
    content = box(b"jumb", descriptor("6a736f6e00110010800000aa00389b71", "c2pa.actions") + box(b"json", json.dumps(assertion).encode()))
    return box(b"jumb", descriptor("6332706100110010800000aa00389b71", "c2pa") + content)


def with_container(data: bytes, fmt: str, rights=False):
    payload = jumbf(rights)
    if fmt == "JPEG":
        app11 = b"JP" + struct.pack(">HI", 1, 1) + payload
        return data[:2] + b"\xff\xeb" + struct.pack(">H", len(app11) + 2) + app11 + data[2:]
    chunk = b"caBX" + payload
    encoded = struct.pack(">I", len(payload)) + chunk + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)
    return data[:-12] + encoded + data[-12:]


@pytest.mark.parametrize("fmt,ext", [("JPEG", ".jpg"), ("PNG", ".png")])
def test_c2pa_container_metadata_roundtrip(tmp_path, tool, image_bytes, fmt, ext):
    data = with_container(image_bytes(fmt), fmt)
    manager = JobManager(tmp_path / "jobs", tool)
    try:
        job = manager.create("a", data, "container" + ext)
        before = await_job(manager, "a", job)
        assert before.status == Status.REVIEW, (before.status, before.metadata, before.error)
        assert before.supported[0].rule == "c2pa-ai-v1"
        manager.start_processing("a", job)
        after = await_job(manager, "a", job)
        assert after.status == Status.COMPLETE, (after.status, after.error, after.verification)
        assert after.verification.safe
        assert "c2pa-ai-v1" in after.verification.removed
    finally:
        manager.close()


def test_c2pa_rights_block_removal(tmp_path, tool, image_bytes):
    manager = JobManager(tmp_path / "jobs", tool)
    try:
        job = manager.create("a", with_container(image_bytes(), "JPEG", rights=True), "rights.jpg")
        snapshot = await_job(manager, "a", job)
        assert snapshot.status == Status.UNSUPPORTED
        assert not snapshot.supported
    finally:
        manager.close()


def test_unrelated_json_does_not_become_c2pa():
    assert detect({"JSON:DigitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"}, "PNG") == []


def test_upstream_signed_credentials_protected(tool):
    file = Path(__file__).parent / "fixtures" / "C.jpg"
    if not file.exists():
        pytest.skip("Fixture upstream opsional tidak tersedia.")
    metadata = tool.inspect(file)
    detections = detect(metadata, "JPEG")
    assert detections and not detections[0].supported
    assert "JSON:Author" in detections[0].evidence
