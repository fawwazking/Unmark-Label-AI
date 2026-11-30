from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class Status(StrEnum):
    VALIDATING = "VALIDATING"
    INSPECTING = "INSPECTING"
    REVIEW = "REVIEW_READY"
    PROCESSING = "PROCESSING"
    VERIFYING = "VERIFYING"
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    NO_MARKERS = "NO_MARKERS"
    UNSUPPORTED = "UNSUPPORTED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


ACTIVE = {Status.VALIDATING, Status.INSPECTING, Status.PROCESSING, Status.VERIFYING}


class UnmarkError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class Cancelled(UnmarkError):
    def __init__(self):
        super().__init__("CANCELLED", "Pekerjaan dibatalkan. File asli tetap tersimpan.")


@dataclass(frozen=True)
class ImageInfo:
    name: str
    format: str
    extension: str
    mime: str
    size: int
    width: int
    height: int
    sha256: str
    pixel_hash: str
    visual_hash: str
    orientation: int
    icc_hash: str


@dataclass(frozen=True)
class Detection:
    rule: str
    title: str
    description: str
    evidence: dict[str, Any]
    delete_tags: tuple[str, ...] = ()
    reason: str = ""

    @property
    def supported(self) -> bool:
        return bool(self.delete_tags)


@dataclass
class Verification:
    source_unchanged: bool
    pixels_equal: bool
    display_equal: bool
    dimensions_equal: bool
    orientation_equal: bool
    icc_equal: bool
    preserved_metadata: bool
    removed: list[str] = field(default_factory=list)
    remaining: list[str] = field(default_factory=list)

    @property
    def safe(self) -> bool:
        return all((self.source_unchanged, self.pixels_equal, self.display_equal,
                    self.dimensions_equal, self.orientation_equal, self.icc_equal,
                    self.preserved_metadata))


@dataclass
class Snapshot:
    id: str
    status: Status
    stage: str
    created_at: float
    updated_at: float
    info: ImageInfo | None = None
    detections: list[Detection] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    verification: Verification | None = None
    output_name: str | None = None
    error: str | None = None
    error_code: str | None = None
    elapsed: float = 0
    exiftool_version: str = ""

    @property
    def supported(self) -> list[Detection]:
        return [d for d in self.detections if d.supported]
