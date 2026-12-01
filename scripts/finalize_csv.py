"""Susun 7 CSV final di data/processed/ sesuai skema proposal.
nodes_university, nodes_course, nodes_job, nodes_skill, edges_course_skill, edges_job_skill, edges_course_prereq"""
from pathlib import Path
import pandas as pd
P = Path(__file__).resolve().parent.parent / "data/processed"

uni = pd.read_csv(P / "nodes_university.csv")[["univ_id", "univ_name", "prodi_name", "curriculum_year", "univ_short"]]
uni["curriculum_year"] = uni.curriculum_year.astype("Int64"); uni.to_csv(P / "nodes_university.csv", index=False, encoding="utf-8")

job = pd.read_csv(P / "nodes_job_candidates.csv").rename(columns={"city": "location", "description": "description_text"})
# ---- atribusi kontributor (data_contributor) ----
# Lowongan: 'sandi' = hanya ada di berkas gabungan Sandi; 'naza' = hanya di scraping baru Naza (Indeed/JobStreet);
# 'sandi+naza' = ditemukan di keduanya (cocok via URL atau via judul+perusahaan).
import re
RAW = P.parent / "raw"
key = lambda t, c: re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip() + "|" + re.sub(r"[^a-z0-9]+", " ", str(c).lower()).strip()
s_raw = pd.read_csv(RAW / "sandi/lowongan_data_ai_indonesia_gabungan.csv", encoding="utf-8-sig")
n_raw = pd.concat([pd.read_csv(f) for f in sorted((RAW / "naza/jobs").glob("jobs_*.csv"))], ignore_index=True)
S_url, S_key = set(s_raw.job_url.dropna()), {key(t, c) for t, c in zip(s_raw.title, s_raw.company)}
N_url, N_key = set(n_raw.job_url.dropna()), {key(t, c) for t, c in zip(n_raw.title, n_raw.company)}
def who(r):
    k = key(r.job_title, r.company); s = r.job_url in S_url or k in S_key; n = r.job_url in N_url or k in N_key
    return "sandi+naza" if s and n else "sandi" if s else "naza"
job["data_contributor"] = [who(r) for r in job.itertuples()]
job = job[["job_id", "job_title", "role_cluster", "company", "location", "seniority_level", "source_portal", "scraped_date", "seniority_source", "job_url", "data_contributor", "description_text"]]
job.to_csv(P / "nodes_job.csv", index=False, encoding="utf-8")
# Kurikulum: rekaman MK enam kampus awal berasal dari CSV Drive milik Sandi (ITERA: CSV Sandi + API publik, Naza);
# enam kampus tambahan (UNS, UT, UIN Salatiga, UB, Telkom Surabaya, Telkom Bandung) dicari Naza.
CONTRIB = {"U01": "sandi", "U02": "sandi", "U03": "sandi", "U04": "sandi", "U05": "sandi", "U06": "sandi+naza"}

ecs = pd.read_csv(P / "edges_course_skill.csv")[["course_id", "skill_id", "relation_type", "confidence_weight", "match_source"]]; ecs.to_csv(P / "edges_course_skill.csv", index=False, encoding="utf-8")
ejs = pd.read_csv(P / "edges_job_skill.csv")[["job_id", "skill_id", "relation_type", "is_mandatory", "mention_count"]]; ejs.to_csv(P / "edges_job_skill.csv", index=False, encoding="utf-8")
epr = pd.read_csv(P / "edges_course_prereq.csv"); crs = pd.read_csv(P / "nodes_course.csv"); sk = pd.read_csv(P / "nodes_skill.csv")
crs["data_contributor"] = crs.univ_id.map(lambda u: CONTRIB.get(u, "naza")); crs.to_csv(P / "nodes_course.csv", index=False, encoding="utf-8")
print("== atribusi lowongan:", job.data_contributor.value_counts().to_dict(), "| MK:", crs.data_contributor.value_counts().to_dict())

# integritas referensial
cid, jid, sid = set(crs.course_id), set(job.job_id), set(sk.skill_id)
chk = {"course_skill: course_id tak dikenal": (~ecs.course_id.isin(cid)).sum(), "course_skill: skill_id tak dikenal": (~ecs.skill_id.isin(sid)).sum(),
       "job_skill: job_id tak dikenal": (~ejs.job_id.isin(jid)).sum(), "job_skill: skill_id tak dikenal": (~ejs.skill_id.isin(sid)).sum(),
       "prereq: source tak dikenal": (~epr.source_course_id.isin(cid)).sum(), "prereq: target tak dikenal": (~epr.target_course_id.isin(cid)).sum(),
       "course: univ_id tak dikenal": (~crs.univ_id.isin(set(uni.univ_id))).sum(), "course_id duplikat": crs.course_id.duplicated().sum(), "job_id duplikat": job.job_id.duplicated().sum(),
       "edge course_skill duplikat": ecs.duplicated(["course_id", "skill_id"]).sum(), "edge job_skill duplikat": ejs.duplicated(["job_id", "skill_id"]).sum()}
print("== 7 CSV final"); [print(f"   {n}: {len(d)} baris") for n, d in [("nodes_university", uni), ("nodes_course", crs), ("nodes_job", job), ("nodes_skill", sk), ("edges_course_skill", ecs), ("edges_job_skill", ejs), ("edges_course_prereq", epr)]]
print("== integritas:", "SEMUA BERSIH" if not any(chk.values()) else {k: int(v) for k, v in chk.items() if v})
