from unmark.registry import detect, metadata_preserved, plan_tags

URI = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"


def test_generic_software_is_not_ai():
    assert detect({"IFD0:Software": "Adobe Photoshop", "XMP-xmp:CreatorTool": "ComfyUI"}, "JPEG") == []


def test_source_and_tool_have_precise_plan():
    detections = detect({"XMP-iptcExt:DigitalSourceType": URI, "XMP-xmp:CreatorTool": "ComfyUI 1.2",
                         "XMP-dc:Rights": "Copyright owner"}, "PNG")
    assert len(detections) == 2
    assert plan_tags(detections) == ("XMP-iptcExt:DigitalSourceType", "XMP-xmp:CreatorTool")


def test_real_capture_and_unrelated_uri_not_ai():
    assert detect({"XMP-iptcExt:DigitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/digitalCapture"}, "JPEG") == []
    assert detect({"XMP-iptcExt:DigitalSourceType": "https://example.com/trainedAlgorithmicMedia"}, "JPEG") == []


def test_c2pa_with_rights_is_not_deletable():
    detections = detect({"JUMBF:Actions": {"digitalSourceType": URI, "copyright": "owner"}}, "JPEG")
    assert len(detections) == 1
    assert not detections[0].supported


def test_ai_c2pa_plan_and_unknown_c2pa():
    assert detect({"JUMBF:Actions": {"digitalSourceType": URI}}, "JPEG")[0].delete_tags == ("JUMBF:all",)
    assert not detect({"JUMBF:ClaimGenerator": "camera"}, "JPEG")[0].supported


def test_preserved_rights_detected():
    before = {"XMP-dc:Rights": "owner", "XMP-iptcExt:DigitalSourceType": URI}
    assert metadata_preserved(before, {"XMP-dc:Rights": "owner"}, ("XMP-iptcExt:DigitalSourceType",))
    assert not metadata_preserved(before, {}, ("XMP-iptcExt:DigitalSourceType",))
