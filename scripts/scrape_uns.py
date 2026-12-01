"""UNS S1 Sains Data (sd.fatisda.uns.ac.id/kurikulum): tabel per semester + deskripsi per MK -> data/raw/naza/kurikulum/kurikulum_uns.csv, uns_deskripsi.json"""
import json, re, time
from pathlib import Path
import pandas as pd, requests
from bs4 import BeautifulSoup
OUT = Path(__file__).resolve().parent.parent / "data/raw/naza/kurikulum"; H = {"User-Agent": "Mozilla/5.0 (tugas kuliah graf sains data)"}
s = BeautifulSoup(requests.get("https://sd.fatisda.uns.ac.id/kurikulum/", headers=H, timeout=30).text, "lxml")
rows, links = [], {}
for a in s.find_all("a", href=True):
    if re.match(r"https://sd\.fatisda\.uns\.ac\.id/kurikulum/[a-z0-9-]+/?$", a["href"]): links.setdefault(re.sub(r"\s+", " ", a.get_text(" ", strip=True)).lower(), a["href"])
for ti, tb in enumerate(s.find_all("table")):
    hdr = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tb.find_all("tr")[0].find_all(["th", "td"])] if tb.find_all("tr") else []
    if not any("Nama Mata Kuliah" in h for h in hdr): continue
    prev = tb.find_previous(string=re.compile(r"^\s*(SMT\s*\d|Semester\s*\d|Mata Kuliah Pilihan|Pilihan)", re.I)); lab = re.sub(r"\s+", " ", str(prev)).strip() if prev else f"tabel{ti}"
    for tr in tb.find_all("tr")[1:]:
        td = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tr.find_all("td")]
        if len(td) >= 5 and re.fullmatch(r"\d+\.?", td[0]): rows.append({"tabel": lab, "nama": td[1], "prasyarat": td[2], "sks": td[3], "teori": td[4] if len(td) > 4 else "", "prak": td[5] if len(td) > 5 else ""})
df = pd.DataFrame(rows); df.to_csv(OUT / "kurikulum_uns.csv", index=False, encoding="utf-8")
print("baris MK:", len(df)); print(df.tabel.value_counts().to_string())
desc = {}
for nm, u in links.items():
    try:
        p = BeautifulSoup(requests.get(u, headers=H, timeout=30).text, "lxml"); m = p.find("main") or p.find("article") or p
        t = re.sub(r"\s+", " ", m.get_text(" ", strip=True)); i = t.find("Deskripsi"); desc[nm] = {"url": u, "text": t[i:i + 2500] if i >= 0 else t[:2500]}
    except Exception as e: print("gagal", u, type(e).__name__)
    time.sleep(1)
json.dump(desc, open(OUT / "uns_deskripsi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("halaman deskripsi MK:", len(desc), "| prasyarat terisi:", (df.prasyarat.str.strip().replace("-", "") != "").sum())
