"""Parse halaman 'Kurikulum Reguler - S1 Sains Data' (Telkom Bandung) yang disimpan manual -> data/raw/naza/kurikulum/kurikulum_telkom_bandung.csv"""
import re
from pathlib import Path
import pandas as pd
from bs4 import BeautifulSoup
ROOT = Path(__file__).resolve().parent.parent
s = BeautifulSoup((ROOT / "data/raw/naza/kurikulum/wave1/telkom_bandung_kurikulum.html").read_text(encoding="utf-8", errors="ignore"), "lxml")
rows = []
for ti, tb in enumerate(s.find_all("table")):
    sem = ti + 1 if ti < 8 else None; cat = "Wajib" if ti < 8 else "Pilihan"
    for tr in tb.find_all("tr"):
        td = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tr.find_all(["td", "th"])]
        if len(td) < 4 or not re.fullmatch(r"\d+", td[0]): continue
        code = re.sub(r"\s+", "", td[1]); jml = td[-1]
        rows.append({"semester": sem, "code": code, "name": td[2], "sks": int(jml) if jml.isdigit() else None, "category": cat})
d = pd.DataFrame(rows); d.to_csv(ROOT / "data/raw/naza/kurikulum/kurikulum_telkom_bandung.csv", index=False, encoding="utf-8")
print(len(d), "MK |", d.category.value_counts().to_dict(), "| per semester:", d.semester.value_counts(dropna=False).sort_index().to_dict(), "| SKS kosong:", d.sks.isna().sum())
print(d[d.semester.isna()].name.tolist()); print([f"{r.semester}:{r.name}" for r in d.itertuples() if r.semester in (5, 6, 7, 8)])
