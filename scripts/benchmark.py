"""Representative local benchmark; temporary generated photo is removed afterwards."""
from pathlib import Path
import json
import os
import platform
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from PIL import Image
from unmark.controller import JobManager
from unmark.exiftool import ExifTool
from unmark.models import ACTIVE, Status


def wait(manager, job):
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        snapshot = manager.get("benchmark", job)
        if snapshot.status not in ACTIVE:
            manager._records[job].future.result(timeout=5)
            return snapshot
        time.sleep(.02)
    raise RuntimeError("Benchmark timeout")


def main():
    folder = ROOT / "test-results"
    folder.mkdir(exist_ok=True)
    file = folder / "benchmark-input.png"
    manager = None
    try:
        Image.frombytes("RGB", (2560, 2048), os.urandom(2560 * 2048 * 3)).save(file, compress_level=1)
        tool = ExifTool()
        tool.run(["-overwrite_original", "-XMP-iptcExt:DigitalSourceType=http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia", str(file)])
        data = file.read_bytes()
        manager = JobManager(tool=tool)
        started = time.monotonic()
        job = manager.create("benchmark", data, "benchmark.png")
        snapshot = wait(manager, job)
        inspection = time.monotonic() - started
        assert snapshot.status == Status.REVIEW, snapshot
        started = time.monotonic()
        manager.start_processing("benchmark", job)
        result = wait(manager, job)
        processing = time.monotonic() - started
        assert result.status == Status.COMPLETE, result
        report = {"platform": platform.platform(), "processor": platform.processor(), "cpu_count": os.cpu_count(),
                  "python": platform.python_version(), "exiftool": tool.version(), "file_bytes": len(data),
                  "dimensions": [2560, 2048], "inspection_seconds": round(inspection, 3),
                  "processing_and_verification_seconds": round(processing, 3), "status": result.status,
                  "note": "Representative synthetic PNG, not an exhaustive 20 MB/40 MP benchmark."}
        (folder / "benchmark.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        manager.discard("benchmark", job)
    finally:
        if manager:
            manager.close()
        file.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
