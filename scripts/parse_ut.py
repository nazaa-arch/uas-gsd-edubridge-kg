"""UT S1 Sains Data (Katalog Non-Pendas 2024/2025, hal. 314-317 cetak): kode, nama, sks, semester (dari posisi kolom 'Paket Arahan')."""
import re, fitz, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; d = fitz.open(ROOT / "data/raw/naza/kurikulum/wave1/ut_katalog_nonpendas_2024_2025.pdf")
CODE = re.compile(r"^[A-Z]{4}\d{4}\*{0,3}$"); rows = []
for pi in range(317, 322):
    pg = d[pi]; W = pg.get_text("words")
    if not any(w[4].startswith("Struktur") or CODE.match(w[4]) for w in W): continue
    # posisi kolom 1..8: angka tunggal 1-8 pada baris header (di atas baris data pertama, paling kanan)
    hdr = sorted([w for w in W if w[4] in list("12345678")], key=lambda w: (round(w[1]), w[0]))
    ys = {}; [ys.setdefault(round(w[1]), []).append(w) for w in hdr]
    cand = [v for v in ys.values() if len({x[4] for x in v}) == 8]; 
    colx = {x[4]: (x[0] + x[2]) / 2 for x in sorted(cand[0], key=lambda w: w[0])[-8:]} if cand else None
    # kolom 'sks' (utama) = kata 'sks' pertama
    sks_x = next((w[0] for w in W if w[4] == "sks"), None); name_x1 = sks_x - 2 if sks_x else 330
    codes = sorted([w for w in W if CODE.match(w[4]) and w[0] < 150], key=lambda w: w[1])
    for k, c in enumerate(codes):
        y0, y1 = c[1] - 3, (codes[k + 1][1] - 3) if k + 1 < len(codes) else pg.rect.height
        band = [w for w in W if y0 <= w[1] < y1]
        name = " ".join(w[4] for w in sorted([w for w in band if c[2] < w[0] < name_x1 and w[1] < c[1] + 25], key=lambda w: (round(w[1] / 4), w[0])))
        sk = [w for w in band if sks_x and abs(w[0] - sks_x) < 25 and w[4].isdigit() and w[1] < c[1] + 8]
        sem = None
        if colx:
            nums = [w for w in band if w[4].isdigit() and w[0] > max(colx.values()) - 400 and w not in sk and abs(w[1] - c[1]) < 12 and w[0] >= min(colx.values()) - 12]
            for w in nums:
                cx = (w[0] + w[2]) / 2; best = min(colx, key=lambda k2: abs(colx[k2] - cx))
                if abs(colx[best] - cx) < 15: sem = int(best)
        rows.append({"code": c[4].strip("*"), "name": re.sub(r"\s+", " ", name).strip(), "sks": int(sk[0][4]) if sk else None, "semester": sem, "elektif_bintang": c[4].endswith("*")})
df = pd.DataFrame(rows).drop_duplicates("code"); df.to_csv(ROOT / "data/raw/naza/kurikulum/kurikulum_ut.csv", index=False, encoding="utf-8")
print(len(df), "MK"); print(df.to_string(index=False))
