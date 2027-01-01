"""Paylasim onizleme gorselini _onizleme/kart.html sayfasindan uretir (1200x630). Favoriler degisince kart.html guncellenir."""
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_page(viewport={"width": 1200, "height": 630})
    g.goto("file://" + __import__("os").path.abspath("_onizleme/kart.html"), wait_until="networkidle")
    g.evaluate("document.fonts.ready")
    assert g.evaluate("[...document.images].every(i=>i.naturalWidth>600)"), "kare yuklenemedi"
    assert g.evaluate("document.fonts.check('700 60px \"Source Serif 4\"')&&[...document.fonts].some(f=>f.status=='loaded')"), "yazi tipi yuklenemedi"
    g.screenshot(path="onizleme.jpg", type="jpeg", quality=86)
