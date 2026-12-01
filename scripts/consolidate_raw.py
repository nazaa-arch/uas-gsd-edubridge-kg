"""Susun data/raw/final/ dari data/raw/sandi/ (apa adanya dari Sandi) dan data/raw/naza/ (milik Naza).

raw/final/ adalah satu-satunya lapisan mentah yang dibaca pipeline (clean_jobs, build_courses, extract_skills):
  final/jobs/lowongan_mentah_gabungan.csv   = scraping Naza (Indeed, JobStreet) + berkas gabungan Sandi, kolom raw_contributor
  final/kurikulum/*                         = berkas kurikulum yang dipakai (berasal dari Sandi atau Naza)
  final/MANIFEST.csv                        = asal tiap berkas, kontributor, dipakai/tidaknya, catatan

Aturan urutan: baris Naza ditaruh lebih dulu, baris Sandi sesudahnya (dedup mempertahankan kemunculan pertama).
Berkas sumber di sandi/ dan naza/ tidak pernah diubah."""
import shutil
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data/raw"; S, N, F = RAW / "sandi", RAW / "naza", RAW / "final"
(F / "jobs").mkdir(parents=True, exist_ok=True); (F / "kurikulum").mkdir(parents=True, exist_ok=True)
man = []

# ---------- lowongan ----------
parts = []
for f in sorted((N / "jobs").glob("jobs_*.csv")):
    d = pd.read_csv(f); d["raw_contributor"] = "naza"; d["origin_file"] = f"naza/jobs/{f.name}"; parts.append(d)
sf = S / "lowongan_data_ai_indonesia_gabungan.csv"; d = pd.read_csv(sf, encoding="utf-8-sig"); d["raw_contributor"] = "sandi"; d["origin_file"] = "sandi/lowongan_data_ai_indonesia_gabungan.csv"; parts.append(d)
jobs = pd.concat(parts, ignore_index=True); jobs.to_csv(F / "jobs/lowongan_mentah_gabungan.csv", index=False, encoding="utf-8")
man.append({"file": "jobs/lowongan_mentah_gabungan.csv", "contributor": "sandi+naza", "origin": f"{len(parts)-1} berkas naza/jobs + sandi/lowongan_data_ai_indonesia_gabungan.csv", "used": True,
            "note": f"{(jobs.raw_contributor=='naza').sum()} baris Naza + {(jobs.raw_contributor=='sandi').sum()} baris Sandi; kolom raw_contributor/origin_file menandai asal"})

# ---------- kurikulum ----------
SANDI_KUR = {"kurikulum_unesa.csv": "", "kurikulum_its.csv": "", "kurikulum_unair.csv": "", "kurikulum_ipb.csv": "", "kurikulum_upnvjatim.csv": ""}
for fn in SANDI_KUR:
    shutil.copy2(S / "kurikulum" / fn, F / "kurikulum" / fn); man.append({"file": f"kurikulum/{fn}", "contributor": "sandi", "origin": f"sandi/kurikulum/{fn}", "used": True, "note": "dipakai apa adanya"})
man.append({"file": "(tidak disalin) sandi/kurikulum/kurikulum_itera.csv", "contributor": "sandi", "origin": "sandi/kurikulum/kurikulum_itera.csv", "used": False,
            "note": "tetap tersimpan di sandi/; header dan delimiter rusak (titik koma), data ITERA diambil dari API publik (Naza) yang strukturnya bersih"})
NAZA_KUR = {"itera_courses_api.json": "API publik sd.itera.ac.id/api/courses", "itera_course_detail.json": "API publik ITERA (2 MK punya halaman detail)",
            "its_silabus_text.csv": "teks silabus PDF ITS per MK", "upn_rps_text.json": "RPS publik UPN Jatim (20 MK)", "kurikulum_uns.csv": "sd.fatisda.uns.ac.id", "uns_deskripsi.json": "deskripsi MK UNS",
            "kurikulum_ut.csv": "Katalog UT 2024/2025 (PDF)", "kurikulum_uin_salatiga.csv": "Dokumen Kurikulum UIN Salatiga 2023 (PDF, diunduh manual)", "kurikulum_ub.csv": "statistika.ub.ac.id (PDF halaman, diunduh manual)",
            "kurikulum_telkom_surabaya.csv": "bds-sby.telkomuniversity.ac.id (PDF halaman, diunduh manual)", "kurikulum_telkom_bandung.csv": "bds.telkomuniversity.ac.id (HTML halaman, disimpan manual)"}
for fn, note in NAZA_KUR.items():
    shutil.copy2(N / "kurikulum" / fn, F / "kurikulum" / fn); man.append({"file": f"kurikulum/{fn}", "contributor": "naza", "origin": f"naza/kurikulum/{fn}", "used": True, "note": note})

pd.DataFrame(man).to_csv(F / "MANIFEST.csv", index=False, encoding="utf-8")
print(f"final/ tersusun: {len(jobs)} baris lowongan mentah, {len(SANDI_KUR) + len(NAZA_KUR)} berkas kurikulum, manifes {len(man)} baris")
