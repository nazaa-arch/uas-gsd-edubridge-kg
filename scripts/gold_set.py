"""Gold set untuk menilai ketepatan label teaches_skill.
  python scripts/gold_set.py make    -> data/gold/gold_set_sheet.csv (untuk penilai) + gold_set_key.csv (kunci, jangan dibagikan)
  python scripts/gold_set.py split   -> berkas Excel terpisah per penilai (gold_set_penilai_1.xlsx sampai _3.xlsx) dengan dropdown berlabel
  python scripts/gold_set.py merge   -> gabungkan ketiga Excel yang sudah diisi ke gold_set_sheet.csv
  python scripts/gold_set.py score   -> precision per penilai, kesepakatan, kappa, dan suara mayoritas dari tiga penilai
Label di Excel: Ya (diajarkan) = 1, Tidak (bukan bagian MK) = 0, Tidak yakin = kosong (dikeluarkan dari hitungan).
Sampel berstrata: 100 pasangan dari nama MK dan 50 dari silabus (acak, seed tetap)."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent; P = ROOT / "data/processed"; G = ROOT / "data/gold"; G.mkdir(exist_ok=True)
SHEET, KEY = G / "gold_set_sheet.csv", G / "gold_set_key.csv"; N_NAMA, N_SILABUS, SEED = 100, 50, 42
PENILAI = {1: "Naza", 2: "Sandi", 3: "Arif"}  # nomor kolom -> nama; ubah di sini bila penilai berganti

def make():
    e = pd.read_csv(P / "edges_course_skill.csv"); c = pd.read_csv(P / "nodes_course.csv"); u = pd.read_csv(P / "nodes_university.csv"); s = pd.read_csv(P / "nodes_skill.csv")
    parts = [e[e.match_source == "nama"].sample(N_NAMA, random_state=SEED), e[e.match_source == "silabus"].sample(N_SILABUS, random_state=SEED)]
    d = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)  # acak urutan agar penilai tidak melihat pola sumber
    d["pair_id"] = ["G%03d" % (i + 1) for i in range(len(d))]
    d = d.merge(c[["course_id", "univ_id", "course_name", "name_en", "description_text"]], on="course_id").merge(u[["univ_id", "univ_short"]], on="univ_id").merge(s[["skill_id", "skill_name", "skill_category"]], on="skill_id")
    d = d.sort_values("pair_id")
    d["deskripsi"] = d.description_text.fillna("").str.replace(r"\s+", " ", regex=True).str[:500]
    sheet = d[["pair_id", "univ_short", "course_name", "name_en", "deskripsi", "skill_name", "skill_category"]].rename(columns={"univ_short": "kampus", "course_name": "mata_kuliah", "name_en": "nama_inggris", "skill_name": "skill", "skill_category": "kategori_skill"})
    for i in PENILAI: sheet[f"penilai_{i}"] = ""
    sheet.to_csv(SHEET, index=False, encoding="utf-8-sig"); d[["pair_id", "course_id", "skill_id", "match_source", "confidence_weight"]].to_csv(KEY, index=False)
    print(f"{len(sheet)} pasangan -> {SHEET}\nkunci -> {KEY} (jangan dibagikan ke penilai)")

LABELS = {"Ya (diajarkan)": 1, "Tidak (bukan bagian MK)": 0, "Tidak yakin": None}

def split():
    """Buat satu berkas Excel per penilai: kolom Penilaian berisi pilihan dropdown berlabel."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.formatting.rule import FormulaRule
    s = pd.read_csv(SHEET).fillna("")
    cols = ["pair_id", "kampus", "mata_kuliah", "nama_inggris", "deskripsi", "skill", "kategori_skill"]
    heads = ["ID", "Kampus", "Mata kuliah", "Nama Inggris", "Deskripsi MK", "Skill", "Kategori skill", "Penilaian (pilih)"]
    widths = [8, 14, 30, 24, 60, 26, 16, 24]
    thin = Side(style="thin", color="D1D5DB")
    for i in PENILAI:
        wb = Workbook(); ws = wb.active; ws.title = "Penilaian"; n = len(s)
        ws.append(heads)
        for _, r in s.iterrows(): ws.append([r[c] for c in cols] + [None])
        for j, w in enumerate(widths, 1): ws.column_dimensions[chr(64 + j)].width = w
        for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1D4ED8"); c.alignment = Alignment(vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2, max_row=n + 1):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
            row[5].font = Font(bold=True)  # skill yang dinilai
            row[7].fill = PatternFill("solid", fgColor="FFF7E6")
        ws.freeze_panes = "C2"; ws.row_dimensions[1].height = 30
        dv = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True, showErrorMessage=True, errorTitle="Pilihan tidak valid", error="Pilih salah satu dari daftar.")
        ws.add_data_validation(dv); dv.add(f"H2:H{n + 1}")
        for label, color in (("Ya (diajarkan)", "C6F6D5"), ("Tidak (bukan bagian MK)", "FED7D7"), ("Tidak yakin", "E5E7EB")):
            ws.conditional_formatting.add(f"H2:H{n + 1}", FormulaRule(formula=[f'$H2="{label}"'], fill=PatternFill("solid", bgColor=color, fgColor=color)))
        g = wb.create_sheet("Panduan", 0)
        for line in ["PANDUAN PENILAI", "", "Tugas: nilai apakah SKILL (kolom F) memang diajarkan di MATA KULIAH (kolom C) pada lembar Penilaian.",
                     "Klik sel di kolom H lalu pilih salah satu dari daftar:", "  • Ya (diajarkan): wajar mahasiswa mempelajari skill itu di MK ini.", "  • Tidak (bukan bagian MK): skill itu bukan bagian MK ini.",
                     "  • Tidak yakin: ragu. Usahakan jarang dipakai.", "", "Aturan:", "  1. Nilai hanya dari nama MK dan deskripsi di lembar. Jangan mencari di internet.",
                     "  2. Bila deskripsi kosong, nilai dari apa yang lazim dipelajari di MK bernama itu pada S1 Sains Data.", "  3. Skill yang sama dengan nama MK tetap dinilai.",
                     "  4. Skill luas (Statistika, Kecerdasan Buatan): pilih Ya bila dibahas sebagai materi, bukan sekadar disinggung.", "  5. Skill alat (Python, SQL, R): pilih Ya hanya bila MK jelas memakai atau mengajarkannya; bila ragu, Tidak yakin.",
                     "  6. Kerjakan sendiri. Jangan berdiskusi atau membandingkan jawaban sebelum ketiganya selesai.", "  7. Jangan mengubah kolom lain, menghapus, atau mengurutkan ulang baris.", "",
                     f"Penilai: {PENILAI[i]} (nomor {i})", "Terisi:"]: g.append([line])
        g["A1"].font = Font(bold=True, size=14); g.column_dimensions["A"].width = 110
        g["B19"] = f"=COUNTA(Penilaian!H2:H{n + 1})&\" dari {n}\""; g["B19"].font = Font(bold=True)
        f = G / f"gold_set_penilai_{i}.xlsx"; wb.save(f); print("->", f)

def merge():
    """Baca ketiga berkas Excel yang sudah diisi, ubah label jadi 1/0/kosong, simpan ke gold_set_sheet.csv."""
    from openpyxl import load_workbook
    s = pd.read_csv(SHEET)[["pair_id", "kampus", "mata_kuliah", "nama_inggris", "deskripsi", "skill", "kategori_skill"]]
    for i in PENILAI:
        fc = G / f"gold_set_penilai_{i}.csv"; f = G / f"gold_set_penilai_{i}.xlsx"
        if fc.exists():  # versi CSV lama (nilai 1/0/kosong) didahulukan bila ada, mis. dari penilai yang sudah mengisi sebelum format Excel
            c = pd.read_csv(fc, encoding="utf-8-sig"); x = pd.DataFrame({"pair_id": c.pair_id, f"penilai_{i}": pd.to_numeric(c[f"penilai_{i}"], errors="coerce")}); f = fc
        else:
            ws = load_workbook(f, data_only=True)["Penilaian"]
            rows = [(r[0], r[7]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
            bad = {v for _, v in rows if v not in LABELS and v is not None}; assert not bad, f"{f.name}: label tidak dikenal {bad}"
            x = pd.DataFrame({"pair_id": [a for a, _ in rows], f"penilai_{i}": [LABELS.get(v) for _, v in rows]})
        assert len(x) == len(s) and set(x.pair_id) == set(s.pair_id), f"{f.name}: baris atau pair_id tidak cocok"
        s = s.merge(x, on="pair_id")
    s.to_csv(SHEET, index=False, encoding="utf-8-sig"); print("digabung ->", SHEET, "| baris:", len(s))

def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((sum(x == v for x in a) / n) * (sum(y == v for y in b) / n) for v in (0, 1))
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)

def fleiss(rows):
    """Kappa Fleiss untuk label biner; rows = daftar tuple label (0/1) dari jumlah penilai yang sama per baris."""
    n = len(rows[0]); N = len(rows)
    p1 = sum(sum(r) for r in rows) / (N * n); pe = p1 ** 2 + (1 - p1) ** 2
    po = sum((sum(r) * (sum(r) - 1) + (n - sum(r)) * (n - sum(r) - 1)) / (n * (n - 1)) for r in rows) / N
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)

def score():
    from itertools import combinations
    s = pd.read_csv(SHEET); k = pd.read_csv(KEY); cols = [f"penilai_{i}" for i in PENILAI]
    for c in cols: s[c] = pd.to_numeric(s[c], errors="coerce")
    d = s.merge(k, on="pair_id")
    for i, c in zip(PENILAI, cols):
        v = d[c].dropna(); print(f"{PENILAI[i]:<6} ({c}): terisi {len(v)}/{len(d)} | precision {v.mean():.3f}" if len(v) else f"{PENILAI[i]} ({c}): belum diisi")
    for (i, ci), (j, cj) in combinations(zip(PENILAI, cols), 2):
        both = d.dropna(subset=[ci, cj])
        if len(both) >= 2:
            a, b = both[ci].astype(int).tolist(), both[cj].astype(int).tolist()
            print(f"{PENILAI[i]} vs {PENILAI[j]}: n={len(both)} | kesepakatan {sum(x == y for x, y in zip(a, b)) / len(a):.3f} | Cohen's kappa {kappa(a, b):.3f}")
    full = d.dropna(subset=cols)
    if len(full) >= 2: print(f"Fleiss' kappa (dinilai ketiganya, n={len(full)}): {fleiss([tuple(int(x) for x in r) for r in full[cols].values]):.3f}")
    # suara mayoritas: butuh minimal 2 penilai yang yakin dan tidak seri; sisanya tidak punya konsensus
    valid = d[cols].notna().sum(axis=1); ones = d[cols].sum(axis=1, skipna=True)
    d["konsensus"] = pd.NA
    d.loc[(valid >= 2) & (ones * 2 > valid), "konsensus"] = 1; d.loc[(valid >= 2) & (ones * 2 < valid), "konsensus"] = 0
    kons = d.dropna(subset=["konsensus"]).assign(konsensus=lambda x: x.konsensus.astype(int), ada_deskripsi=lambda x: x.deskripsi.fillna("").str.len() > 0)
    if len(kons):
        print(f"\nKonsensus (suara mayoritas): {len(kons)}/{len(d)} pasangan | precision {kons.konsensus.mean():.3f} | tanpa konsensus (seri atau terlalu banyak 'tidak yakin'): {len(d) - len(kons)}")
        print("per sumber label:"); print(kons.groupby("match_source").konsensus.agg(["count", "mean"]).round(3).to_string())
        print("per ketersediaan deskripsi MK (False = dinilai dari nama saja, hanya kewajaran):"); print(kons.groupby("ada_deskripsi").konsensus.agg(["count", "mean"]).round(3).to_string())

if __name__ == "__main__":
    {"make": make, "split": split, "merge": merge, "score": score}[sys.argv[1] if len(sys.argv) > 1 else "make"]()
