"""Parse PDF kurikulum yang diunduh manual: UB S1 Sains Data (ub_s1_sainsdata.pdf) dan Telkom Surabaya (telkom_obe_mbkm.pdf).
Keluaran: data/raw/naza/kurikulum/kurikulum_ub.csv, kurikulum_telkom_surabaya.csv"""
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent; W = ROOT / "data/raw/naza/kurikulum/wave1"; OUT = ROOT / "data/raw/naza/kurikulum"
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
clean = lambda s: re.sub(r"[-]", "", s).strip()  # buang karakter ikon (private-use) dari situs
lines = lambda f: [c for c in (clean(l) for l in (W / f).read_text(encoding="utf-8").replace("=====PAGE=====", "\n").split("\n")) if c and "http" not in c]

# ---------------- Brawijaya ----------------
SKIP = {"Semester", "Nama Mata Kuliah", "Bobot SKS", "Teori", "Praktikum", "Daftar Mata Kuliah Wajib", "Profil", "Akademik", "Laboratorium", "Jaminan Mutu", "Pendaftaran"}
L = lines("ub_s1_sainsdata.txt"); rows, name, sem, nums, cat = [], [], None, [], "Wajib"
for l in L:
    if l.startswith("Kurikulum MBKM"): break
    if l.startswith("Daftar Mata Kuliah Pilihan dalam Program Studi"): cat = "Pilihan"; name, nums = [], []; continue
    if l.startswith("Daftar Mata Kuliah Pilihan Luar Program Studi"): break   # MK lintas fakultas: bukan MK prodi, tidak dipakai
    if l in SKIP or l.startswith("(") or l.startswith("//"): continue
    if l in ROMAN and not name: sem = ROMAN[l]; nums = []; continue
    if l.startswith("Antara IV"): sem = None; name, nums = [], []; continue
    if l.isdigit():
        if name: nums.append(int(l))
        if name and len(nums) == 2:
            nm = re.sub(r"\s+", " ", " ".join(name)); en = ""
            if " / " in nm: nm, en = [x.strip() for x in nm.split(" / ", 1)]
            rows.append({"semester": sem, "name": nm, "name_en": en, "sks": nums[0] + nums[1], "category": cat}); name, nums = [], []
        continue
    name.append(l)
ub = pd.DataFrame(rows); ub.to_csv(OUT / "kurikulum_ub.csv", index=False, encoding="utf-8")
print("UB:", len(ub), "MK |", ub.category.value_counts().to_dict(), "| semester:", ub.semester.value_counts(dropna=False).sort_index().to_dict())

# ---------------- Telkom Surabaya ----------------
FOOT = re.compile(r"^(\d{2}/\d{2}/\d{4}|Kurikulum OBE|https?://|\d/7$)")
T = [l for l in lines("telkom_obe_mbkm.txt") if not FOOT.match(l)]; rows, sem, cat, name = [], None, "Wajib", None
start = next(i for i, l in enumerate(T) if l == "Semester 1")
for l in T[start:]:
    m = re.fullmatch(r"Semester (\d)", l)
    if m: sem = int(m.group(1)); name = None; continue
    if l == "Mata Kuliah Pilihan" and sem == 8: cat, sem, name = "Pilihan", None, None; continue
    if l.startswith("Merdeka Belajar"): break
    if l in ("Mata Kuliah", "SKS", "INFO", "Mata Kuliah Pilihan"): continue
    if l.isdigit() and name: rows.append({"semester": sem, "name": name, "sks": int(l), "category": cat}); name = None; continue
    name = l if name is None else name + " " + l
tk = pd.DataFrame(rows); tk.to_csv(OUT / "kurikulum_telkom_surabaya.csv", index=False, encoding="utf-8")
print("Telkom Surabaya:", len(tk), "MK |", tk.category.value_counts().to_dict(), "| semester:", tk.semester.value_counts(dropna=False).sort_index().to_dict())
print("\nUB:", ub.name.tolist()); print("\nTelkom:", tk.name.tolist())
