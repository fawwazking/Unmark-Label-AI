"""Capture repository screenshots using synthetic demo photos only.

Run the app first. Requires the development dependencies and installed Edge/Chrome.
"""
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def main():
    target = ROOT / "docs" / "screenshots"
    target.mkdir(parents=True, exist_ok=True)
    candidates = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
                  Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")]
    executable = next((str(p) for p in candidates if p.exists()), None)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, executable_path=executable)
        context = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = context.new_page()
        page.goto("http://127.0.0.1:8501")
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible(timeout=30000)

        def capture(filename, width=1440):
            page.set_viewport_size({"width": width, "height": 1000})
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(250)
            main_element = page.locator('[data-testid="stMain"]')
            height = main_element.evaluate("e => e.scrollHeight")
            page.set_viewport_size({"width": width, "height": min(2400, max(1000, height + 40))})
            page.screenshot(path=str(target / filename), full_page=True)

        capture("studio.png")
        page.locator('input[type="file"]').set_input_files(str(ROOT / "demo" / "foto_ai_contoh.jpg"))
        process = page.get_by_role("button", name="Hapus penanda & buat salinan", exact=True)
        expect(process).to_be_visible(timeout=30000)
        # Remove incidental focus rings caused by the screenshot automation.
        page.get_by_role("heading", name=re.compile("kelompok penanda")).click()
        capture("review.png")
        process.click()
        expect(page.get_by_role("button", name="Unduh salinan", exact=True)).to_be_visible(timeout=30000)
        page.get_by_role("heading", name=re.compile("File siap")).click()
        capture("result.png")
        capture("mobile.png", width=375)
        page.get_by_role("button", name="Proses foto lain", exact=True).click()
        expect(page.get_by_role("heading", name=re.compile("Siapkan fotomu"))).to_be_visible()
        context.close()
        browser.close()
    print("Screenshots saved to docs/screenshots (synthetic fixture only).")


if __name__ == "__main__":
    main()
