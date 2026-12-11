"""Toma la captura docs/dashboard.png del tablero (se ejecuta en GitHub Actions)."""
from pathlib import Path

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={"width": 1280, "height": 900})
    page.goto((DOCS / "index.html").as_uri())
    page.wait_for_function("document.querySelectorAll('.js-plotly-plot .main-svg').length >= 5", timeout=30000)
    page.wait_for_timeout(1500)
    page.screenshot(path=str(DOCS / "dashboard.png"), full_page=True)
    b.close()
print("Captura lista:", DOCS / "dashboard.png")
