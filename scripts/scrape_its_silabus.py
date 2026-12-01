"""Ambil silabus per MK dari halaman kurikulum ITS S1 Sains Data -> sumber description_text.
Keluaran: data/raw/naza/kurikulum/its_silabus/*.pdf dan data/raw/naza/kurikulum/its_silabus_text.csv"""
import re, time
from pathlib import Path
import fitz, pandas as pd, requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/raw/naza/kurikulum"; PDF = OUT / "its_silabus"; PDF.mkdir(parents=True, exist_ok=True)
URL = "https://www.its.ac.id/statistika/akademik/program-studi/s1-sains-data/kurikulum-2023-2028/"
H = {"User-Agent": "Mozilla/5.0 (tugas kuliah graf sains data)"}

soup = BeautifulSoup(requests.get(URL, headers=H, timeout=30).text, "lxml")
rows, seen = [], set()
for tr in soup.find_all("tr"):
    tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
    links = [a["href"] for a in tr.find_all("a", href=True) if a["href"].lower().endswith(".pdf")]
    if len(tds) >= 4 and re.fullmatch(r"[A-Z]{2}\d{6}|[A-Z]{2}\d{4}\w*", tds[1]) and links and tds[1] not in seen:
        seen.add(tds[1])
        rows.append({"course_code": tds[1], "course_name": tds[2], "silabus_url": links[0],
                     "rps_url": links[1] if len(links) > 1 else ""})
print("MK dengan silabus:", len(rows))

for r in rows:
    f = PDF / f"{r['course_code']}.pdf"
    try:
        if not f.exists():
            f.write_bytes(requests.get(r["silabus_url"], headers=H, timeout=40).content); time.sleep(1)
        with fitz.open(f) as d:
            r["silabus_text"] = re.sub(r"\s+", " ", " ".join(p.get_text() for p in d)).strip()
    except Exception as e:
        r["silabus_text"] = ""; print("gagal", r["course_code"], type(e).__name__)
df = pd.DataFrame(rows); df.to_csv(OUT / "its_silabus_text.csv", index=False, encoding="utf-8")
print(df.silabus_text.str.len().describe().round(0).to_string())
print("teks kosong (kemungkinan PDF scan):", (df.silabus_text.str.len() < 200).sum())
