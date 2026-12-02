"""Gabungkan data mentah lowongan, dedup, saring relevansi, turunkan role_cluster & seniority.
Masukan : data/raw/final/jobs/lowongan_mentah_gabungan.csv (hasil scripts/consolidate_raw.py)
Keluaran: data/processed/nodes_job_candidates.csv, data/processed/jobs_rejected.csv (untuk audit)"""
import argparse, glob, re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data/raw/final/jobs/lowongan_mentah_gabungan.csv"); df["_file"] = df.origin_file  # disusun scripts/consolidate_raw.py (Naza + Sandi)
n0 = len(df)

# urutan penting: yang lebih spesifik di atas
RULES = [("MLE", r"machine learning|\bml\b|mlops|deep learning"),
         ("MLE", r"\bai\b|artificial intelligence|\bllm\b|gen ?ai|generative|nlp|computer vision|prompt"),  # keputusan proposal: AI Engineer digabung ke MLE (5 klaster: DS, DA, DE, MLE, BI)
         ("DE",  r"data engineer|data platform|etl|big data|analytics engineer|data architect|data pipeline|database engineer"),
         ("DS",  r"data scien|data science|data mining|statistician|quantitative"),
         ("BI",  r"business intelligence|\bbi\b|power ?bi|tableau|data visuali|reporting analyst|dashboard"),
         ("DA",  r"data analy|analis data|analytics|business analyst|insight|data specialist|data officer|data associate")]
NOISE = r"microbiolog|analytical development|sales|marketing|accountant|teacher|nurse|chemist|geolog|civil|mechanical|project manager|hr |recruit|customer service|driver|waiter"

def cluster(t):
    t = str(t).lower()
    if re.search(r"data cent(er|re)", t): return None
    strong = re.search(r"data analy|data scien|data engineer|machine learning|business intelligence|ai engineer|analis data", t)
    if re.search(NOISE, t) and not strong: return None
    for k, rx in RULES:
        if re.search(rx, t): return k
    return None

def seniority(title, desc):
    t = str(title).lower()
    if re.search(r"intern|magang|trainee|apprentice", t): return "Intern", "judul"
    if re.search(r"junior|\bjr\b|entry|fresh|associate|graduate", t): return "Junior", "judul"
    if re.search(r"senior|\bsr\b|lead|principal|head|staff|manager|director", t): return "Senior", "judul"
    m = re.findall(r"(\d{1,2})\s*(?:\+|-|–|to)?\s*(?:\d{1,2})?\s*(?:years?|tahun)", str(desc).lower())
    if m:
        y = min(int(x) for x in m)
        return ("Junior" if y <= 1 else "Mid" if y <= 4 else "Senior"), "deskripsi"
    return "Mid", "default"

df["role_cluster"] = df.title.map(cluster)
FOREIGN = r"bangkok|thailand|singapore|kuala lumpur|malaysia|manila|philippines|ho chi minh|hanoi|vietnam|mumbai|india|dubai|japan|tokyo|china|hong kong|australia"
def norm_city(loc):
    first = str(loc).split(",")[0].strip()
    l = first.lower()
    if re.search(r"jakarta|cempaka|kebayoran|tebet|kuningan|sudirman|setiabudi", l): return "Jakarta"
    if re.search(r"tangerang|bsd|serpong", l): return "Tangerang"
    if re.search(r"bekasi|cikarang", l): return "Bekasi"
    if re.search(r"depok", l): return "Depok"
    if re.search(r"bogor", l): return "Bogor"
    if re.search(r"yogya|sleman|bantul", l): return "Yogyakarta"
    if re.search(r"surabaya|sidoarjo", l): return "Surabaya"
    if re.search(r"bandung", l): return "Bandung"
    if l in ("indonesia", "remote", "hybrid", "nan", "") or "remote" in l: return "Remote/Tidak disebut"
    return first
df["city"] = df.location.map(norm_city)
df["_key"] = df.title.str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip() + "|" + df.company.fillna("").str.lower().str.strip() + "|" + df.city.str.lower()
sen = df.apply(lambda r: seniority(r.title, r.description), axis=1, result_type="expand"); df["seniority_level"], df["seniority_source"] = sen[0], sen[1]
df["desc_len"] = df.description.fillna("").str.len()

rej = pd.DataFrame()
bad = df[df.location.fillna("").str.lower().str.contains(FOREIGN, regex=True)].assign(reject_reason="di luar Indonesia"); rej = pd.concat([rej, bad]); df = df.drop(bad.index)
bad = df[df.role_cluster.isna()].assign(reject_reason="judul tidak relevan"); rej = pd.concat([rej, bad]); df = df[df.role_cluster.notna()]
bad = df[df.desc_len < 300].assign(reject_reason="deskripsi terlalu pendek"); rej = pd.concat([rej, bad]); df = df[df.desc_len >= 300]
d1 = df.drop_duplicates("job_url"); d2 = d1.drop_duplicates("_key")
rej = pd.concat([rej, df[~df.index.isin(d2.index)].assign(reject_reason="duplikat")]); df = d2.copy()

df = df.sort_values("date_posted", ascending=False).reset_index(drop=True)
df["job_id"] = ["J%05d" % (i + 1) for i in range(len(df))]
out = df.rename(columns={"title": "job_title", "site": "source_portal"})
out["scraped_date"] = out.scraped_at.astype(str).str[:10]
cols = ["job_id","job_title","role_cluster","company","city","seniority_level","seniority_source","source_portal","scraped_date","date_posted","job_url","description"]
(ROOT/"data/processed").mkdir(exist_ok=True)
out[cols].to_csv(ROOT/"data/processed/nodes_job_candidates.csv", index=False, encoding="utf-8")
rej[["title","company","location","reject_reason","_file"]].to_csv(ROOT/"data/processed/jobs_rejected.csv", index=False, encoding="utf-8")
print(f"mentah {n0} -> lolos {len(out)} | ditolak {len(rej)}"); print(rej.reject_reason.value_counts().to_string())
print("\nrole_cluster:\n", out.role_cluster.value_counts().to_string()); print("\nseniority:\n", out.seniority_level.value_counts().to_string())
print("\nsumber seniority:\n", out.seniority_source.value_counts().to_string()); print("\nkota teratas:\n", out.city.value_counts().head(6).to_string())
