"""Create synthetic fixtures locally; never downloads or uploads user photos."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageCms
from unmark.exiftool import ExifTool


def main():
    folder = ROOT / "demo"
    folder.mkdir(exist_ok=True)
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    tool = ExifTool()
    for extension in ("jpg", "png"):
        file = folder / f"foto_ai_contoh.{extension}"
        image = Image.new("RGB", (540, 960), "#dfc8a9")
        for y in range(500, 960):
            for x in range(540):
                image.putpixel((x, y), (104, 109, 81) if y > 690 else (185, 104, 66))
        image.save(file, icc_profile=profile)
        tool.run(["-overwrite_original", "-XMP-iptcExt:DigitalSourceType=http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia",
                  "-XMP-xmp:CreatorTool=ComfyUI demo", "-XMP-dc:Rights=Unmark synthetic test fixture", "-XMP-dc:Creator=Unmark test", str(file)])
        print(file)
    print("Fixture sintetis untuk menguji metadata; bukan bukti perilaku label Instagram.")


if __name__ == "__main__":
    main()
