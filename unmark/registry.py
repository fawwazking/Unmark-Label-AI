from __future__ import annotations

import json
import re
from typing import Any

from .models import Detection

# Versioned, conservative allowlist. Merely using Photoshop is not proof of AI.
AI_TERMS = {"trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia", "compositeSynthetic"}
AI_URI = re.compile(r"https?://cv\.iptc\.org/newscodes/digitalsourcetype/([A-Za-z]+)", re.I)
KNOWN_TOOLS = re.compile(r"^(?:DALL[ -]?E|Midjourney|Stable Diffusion|ComfyUI|Adobe Firefly|OpenAI)(?:\b|[ /_-])", re.I)
JUMBF_PREFIXES = ("JUMBF:", "C2PA:")
RIGHTS_PATTERN = re.compile(r"copyright|license|licence|rights|creator|author|credit|attribution", re.I)


def has_ai_source(value: Any) -> bool:
    encoded = json.dumps(value, ensure_ascii=False)
    return any(match.group(1) in AI_TERMS for match in AI_URI.finditer(encoded))


def protected_in_manifest(value: Any) -> bool:
    if isinstance(value, dict):
        return any(RIGHTS_PATTERN.search(str(k)) or protected_in_manifest(v) for k, v in value.items())
    if isinstance(value, list):
        return any(protected_in_manifest(v) for v in value)
    # Plain assertion labels can name a rights assertion outside structured JSON.
    return isinstance(value, str) and bool(re.search(r"(?:stds\.schema-org|stds\.iptc|c2pa)\.(?:creativework|rights|copyright)", value, re.I))


def detect(metadata: dict, image_format: str) -> list[Detection]:
    detections: list[Detection] = []
    source_tags = {k: v for k, v in metadata.items()
                   if k == "XMP-iptcExt:DigitalSourceType" and has_ai_source(v)}
    if source_tags:
        detections.append(Detection(
            "iptc-ai-source-v1", "Jenis sumber AI", "Penanda standar yang menyatakan pembuatan atau penyuntingan dengan AI.",
            source_tags, ("XMP-iptcExt:DigitalSourceType",),
            "Nilai DigitalSourceType cocok dengan URI AI dalam registry IPTC.",
        ))
    has_container = any(k.startswith(JUMBF_PREFIXES) for k in metadata)
    # ExifTool exposes assertions under JSON/CBOR. Include them only when an
    # actual JUMBF/C2PA container exists, so unrelated PNG JSON is not mislabelled.
    jumbf = {k: v for k, v in metadata.items()
             if has_container and k.startswith((*JUMBF_PREFIXES, "CBOR:", "JSON:"))}
    if jumbf:
        ai = has_ai_source(jumbf)
        rights = protected_in_manifest(jumbf)
        supported = ai and not rights and image_format in {"JPEG", "PNG"}
        reason = ("Kredensial memuat URI sumber AI yang dikenali. Blok kredensial akan dihapus seluruhnya."
                  if supported else "Blok kredensial mengandung informasi kredit/hak yang dilindungi. Pemrosesan blok belum didukung."
                  if rights else "Kredensial asal ditemukan, tetapi penggunaan AI tidak dapat dipastikan dari penanda yang dikenali.")
        detections.append(Detection("c2pa-ai-v1", "Kredensial asal (C2PA)",
                                    "Blok asal-usul dan riwayat pembuatan foto.", jumbf,
                                    ("JUMBF:all",) if supported else (), reason))
    if source_tags or has_ai_source(jumbf):
        tools = {k: v for k, v in metadata.items()
                 if k in {"XMP-xmp:CreatorTool", "IFD0:Software"}
                 and isinstance(v, str) and KNOWN_TOOLS.match(v)}
        if tools:
            detections.append(Detection("ai-tool-v1", "Aplikasi pembuat", "Nama generator AI yang terkait dengan penanda sumber AI.",
                                        tools, tuple(tools), "Nama alat cocok dengan allowlist dan disertai bukti sumber AI."))
    parameters = {k: v for k, v in metadata.items() if k.lower() == "png:parameters"
                  and isinstance(v, str) and re.search(r"Steps:\s*\d+.*Sampler:.*Seed:", v, re.S)}
    if parameters:
        detections.append(Detection("png-generation-parameters-v1", "Parameter generasi PNG",
                                    "Parameter generasi terdeteksi; penghapusan tag ini belum didukung.", parameters,
                                    (), "Belum ada jalur penghapusan tag PNG ini yang terverifikasi."))
    return detections


def plan_tags(detections: list[Detection]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(tag for detection in detections for tag in detection.delete_tags))


def metadata_preserved(before: dict, after: dict, targets: tuple[str, ...]) -> bool:
    """Compare non-target descriptive metadata; ignore filesystem/serialization details."""
    families = ("XMP-", "IPTC:", "IFD0:", "ExifIFD:", "GPS:", "ICC_Profile:", "Photoshop:", "PNG:")
    serialization = {"XMP-x:XMPToolkit", "Photoshop:IPTCDigest", "PNG:ImageSize", "PNG:ImageDataSize"}
    target_names = set(targets)
    for key, value in before.items():
        if not key.startswith(families) or key in serialization or key in target_names:
            continue
        if after.get(key) != value:
            return False
    return True
