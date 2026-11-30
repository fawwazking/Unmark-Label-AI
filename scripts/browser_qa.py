"""Exercise a running local app using an installed Edge or Chrome browser."""
from pathlib import Path
import json
import re
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent.parent


def main():
    folder = ROOT / "test-results"
    folder.mkdir(exist_ok=True)
    candidates = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
                  Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")]
    executable = next((str(p) for p in candidates if p.exists()), None)
    report = {"viewports": [], "errors": [], "remote_requests": [], "cases": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=executable)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()
        page.on("pageerror", lambda error: report["errors"].append(str(error)))
        page.on("request", lambda request: report["remote_requests"].append(request.url)
                if not request.url.startswith(("http://127.0.0.1:8501", "ws://127.0.0.1:8501", "data:")) else None)
        page.goto("http://127.0.0.1:8501")
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible(timeout=30000)
        def screenshot(name):
            main = page.locator('[data-testid="stMain"]')
            height = main.evaluate('(e)=>e.scrollHeight') if main.count() else 1200
            current = page.viewport_size
            page.set_viewport_size({"width": current["width"], "height": min(2400, max(1000, height + 60))})
            page.screenshot(path=str(folder / name), full_page=True)
        for width in [375, 768, 1024, 1440]:
            page.set_viewport_size({"width": width, "height": 1000})
            page.wait_for_timeout(500)
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            report["viewports"].append({"width": width, "horizontal_overflow": overflow})
            screenshot(f"upload-{width}.png")
            assert not overflow, f"Horizontal overflow at {width}"
        page.get_by_role("button", name="Cara kerja", exact=True).click()
        expect(page.get_by_role("dialog")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.get_by_role("dialog")).not_to_be_visible()
        expect(page.get_by_role("button", name="Cara kerja", exact=True)).to_be_focused()
        report["dialog_focus_restored"] = True
        page.locator('input[type="file"]').set_input_files(str(ROOT / "demo" / "foto_ai_contoh.jpg"))
        process = page.get_by_role("button", name="Hapus penanda & buat salinan", exact=True)
        expect(process).to_be_visible(timeout=30000)
        screenshot("review-1440.png")
        page.get_by_role("button", name="Lihat detail teknis", exact=True).click()
        expect(page.get_by_role("dialog")).to_be_visible()
        page.get_by_role("button", name="Tutup detail", exact=True).click()
        expect(page.get_by_role("dialog")).not_to_be_visible()
        process.click()
        download = page.get_by_role("button", name="Unduh salinan", exact=True)
        expect(download).to_be_visible(timeout=30000)
        screenshot("result-1440.png")
        with page.expect_download() as download_info:
            download.click()
        downloaded = download_info.value
        assert downloaded.suggested_filename == "foto_ai_contoh_clean.jpg"
        downloaded.save_as(str(folder / downloaded.suggested_filename))
        report["download"] = downloaded.suggested_filename
        page.set_viewport_size({"width": 375, "height": 900})
        screenshot("result-375.png")
        assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        page.emulate_media(reduced_motion="reduce")
        assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        report["cases"].append("JPG upload, metadata review, details, process, verified download")
        page.get_by_role("button", name="Proses foto lain", exact=True).click()
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible()
        page.locator('input[type="file"]').set_input_files(str(ROOT / "demo" / "foto_ai_contoh.png"))
        expect(process).to_be_visible(timeout=30000)
        process.click()
        expect(download).to_be_visible(timeout=30000)
        report["cases"].append("PNG processed to verified result")
        page.get_by_role("button", name="Proses foto lain", exact=True).click()
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible()
        from PIL import Image
        clean = folder / "clean.jpg"
        Image.new("RGB", (32, 48), "white").save(clean)
        page.locator('input[type="file"]').set_input_files(str(clean))
        expect(page.get_by_role("heading", name=re.compile("Tidak ada penanda"))).to_be_visible(timeout=30000)
        expect(process).not_to_be_visible()
        page.get_by_role("button", name="Proses foto lain", exact=True).click()
        report["cases"].append("Clean image does not offer empty processing")
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible()
        page.locator('input[type="file"]').set_input_files({"name":"broken.jpg","mimeType":"image/jpeg","buffer":b"not a jpeg"})
        expect(page.get_by_role("heading", name="Pilih foto lain.")).to_be_visible(timeout=30000)
        expect(page.get_by_text("Foto tidak dapat dibaca atau rusak. Pilih file lain.", exact=True)).to_be_visible()
        page.get_by_role("button", name="Pilih ulang", exact=True).click()
        report["cases"].append("Corrupt image gives actionable validation error")
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible()
        page.set_viewport_size({"width": 1440,"height":1000})
        page.evaluate("document.documentElement.style.zoom='2'")
        assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        report["zoom_200_no_horizontal_overflow"] = True
        page.evaluate("document.documentElement.style.zoom='1'")
        screenshot("final-upload.png")
        context.close()
        browser.close()
    (folder / "browser-qa.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    assert not report["errors"], report["errors"]
    assert not report["remote_requests"], report["remote_requests"]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
