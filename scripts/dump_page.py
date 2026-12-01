"""Render halaman (JS) dengan Playwright, simpan teks + daftar tautan + panggilan JSON. Pemakaian: python dump_page.py <nama> <url>"""
import sys, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright
name, url = sys.argv[1], sys.argv[2]; out = Path(__file__).resolve().parent.parent / "data/raw/naza/kurikulum/web"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130 Safari/537.36"); js = []
    pg.on("response", lambda r: js.append(r.url) if "json" in r.headers.get("content-type", "") and "google" not in r.url else None)
    pg.goto(url, wait_until="networkidle", timeout=60000); pg.wait_for_timeout(2000)
    txt = pg.inner_text("body"); links = [(a.inner_text().strip()[:60], a.get_attribute("href")) for a in pg.query_selector_all("a[href]")]
    (out / f"{name}.txt").write_text(txt, encoding="utf-8"); (out / f"{name}.links.json").write_text(json.dumps({"links": links, "json": js}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name}: {len(txt)} karakter, {len(links)} tautan, {len(js)} panggilan JSON"); b.close()
