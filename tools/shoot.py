"""Capture real screenshots of the running LeadForge app via Playwright.

Streamlit must already be running on the given port:
    streamlit run app.py --server.port 8533
    python tools/shoot.py http://localhost:8533

Streamlit renders its content inside an internal scroll container (not the
document body), so we use a tall viewport plus a container-aware scroll helper
to capture distinct regions.
"""
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"

# JS: scroll the largest scrollable element (Streamlit's main container) and the
# window, to either a pixel offset or the very bottom ("end").
SCROLL_JS = """
(target) => {
  let best = document.scrollingElement || document.body, gap = 0;
  for (const e of document.querySelectorAll('*')) {
    const g = e.scrollHeight - e.clientHeight;
    if (g > gap && getComputedStyle(e).overflowY !== 'visible') { gap = g; best = e; }
  }
  const y = target === 'end' ? best.scrollHeight : target;
  best.scrollTop = y;
  window.scrollTo(0, target === 'end' ? document.body.scrollHeight : target);
}
"""


def main(url: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        # Tall viewport so the whole single-page app fits without an inner scroll.
        page = browser.new_page(
            viewport={"width": 1500, "height": 1600}, device_scale_factor=2
        )

        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector("h1", timeout=60000)
        page.wait_for_selector('[data-testid="stDataFrame"]', timeout=60000)
        page.wait_for_function(
            "document.body.innerText.includes('LeadForge') && "
            "document.body.innerText.includes('Avg score')",
            timeout=60000,
        )
        time.sleep(5)  # let progress columns / layout settle

        # 1) Dashboard hero — banner, KPIs, leads table (top of the app).
        page.evaluate(SCROLL_JS, 0)
        time.sleep(1)
        page.screenshot(path=str(OUT / "dashboard.png"))
        print("saved dashboard.png")

        # 2) Detail view + scoring — scroll the inner container to the bottom.
        page.evaluate(SCROLL_JS, "end")
        time.sleep(2)
        page.screenshot(path=str(OUT / "detail.png"))
        print("saved detail.png")

        # 3) "Run scrape (demo)" expander, opened — back to the top first.
        page.evaluate(SCROLL_JS, 0)
        time.sleep(1)
        try:
            page.get_by_text("Run scrape (demo)").first.click()
            time.sleep(2)
            page.screenshot(path=str(OUT / "scrape.png"))
            print("saved scrape.png")
        except Exception as e:  # noqa: BLE001
            print("scrape expander shot skipped:", e)

        browser.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8533")
