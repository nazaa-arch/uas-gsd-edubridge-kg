"""Scrape JobStreet Indonesia (id.jobstreet.com) dengan Playwright. Aman diulang: id yang sudah ada dilewati.
Keluaran: data/raw/naza/jobs/jobs_jobstreet_<keyword>_<tanggal>.csv  (kolom disamakan dengan keluaran jobspy)"""
import argparse, datetime as dt, re, time
from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "data/raw/naza/jobs"
KW = {"Data Scientist": "data-scientist", "Data Analyst": "data-analyst", "Data Engineer": "data-engineer",
      "Machine Learning Engineer": "machine-learning-engineer", "AI Engineer": "ai-engineer", "Business Intelligence": "business-intelligence"}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
ap = argparse.ArgumentParser(); ap.add_argument("--pages", type=int, default=2); ap.add_argument("--extra", action="store_true", help="pakai kata kunci tambahan"); ap.add_argument("--intern", action="store_true", help="pakai kata kunci magang/internship"); ap.add_argument("--delay", type=float, default=1.5); a = ap.parse_args()
EXTRA = {"Data Science": "data-science", "Analis Data": "analis-data", "Junior Data Analyst": "junior-data-analyst", "Data Science Intern": "data-science-intern",
         "BI Developer": "bi-developer", "MLOps": "mlops-engineer", "Analytics Engineer": "analytics-engineer", "Power BI": "power-bi", "NLP Engineer": "nlp-engineer", "Data Architect": "data-architect"}
INTERN = {"Magang Data": "magang-data", "Data Analyst Intern": "data-analyst-intern", "Internship Data": "internship-data", "Magang Data Analyst": "magang-data-analyst",
          "Data Engineer Intern": "data-engineer-intern", "Machine Learning Intern": "machine-learning-intern", "AI Intern": "ai-intern", "Business Intelligence Intern": "business-intelligence-intern"}
if a.extra: KW = EXTRA
if a.intern: KW = INTERN
today = dt.date.today().isoformat()
blocked = lambda pg: "just a moment" in pg.title().lower()
t = lambda el, s: (el.query_selector(s).inner_text().strip() if el.query_selector(s) else "")

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(user_agent=UA)
    for kw, slug in KW.items():
        f = OUT / f"jobs_jobstreet_{slug.replace('-', '_')}_{today}.csv"
        if f.exists(): print("[skip]", f.name); continue
        rows, seen = [], set()
        for page in range(1, a.pages + 1):
            try:
                pg.goto(f"https://id.jobstreet.com/id/{slug}-jobs?page={page}", wait_until="domcontentloaded", timeout=45000); pg.wait_for_timeout(2500)
            except Exception as e: print("[gagal halaman]", kw, page, type(e).__name__); break
            if blocked(pg): print("[STOP] pemeriksaan anti-bot muncul; berhenti, tidak dilewati.", flush=True); break
            cards = pg.query_selector_all('[data-automation="normalJob"]')
            if not cards: break
            for c in cards:
                jid = c.get_attribute("data-job-id")
                if not jid or jid in seen: continue
                seen.add(jid)
                rows.append({"id": f"js-{jid}", "site": "jobstreet", "job_url": f"https://id.jobstreet.com/id/job/{jid}", "title": t(c, '[data-automation="jobTitle"]'),
                             "company": t(c, '[data-automation="jobCompany"]'), "location": t(c, '[data-automation="jobLocation"]') + ", Indonesia",
                             "date_posted": t(c, '[data-automation="jobListingDate"]'), "search_keyword": kw})
            time.sleep(a.delay)
        for r in rows:  # halaman detail -> deskripsi lengkap
            if blocked(pg): print("[STOP] anti-bot di halaman detail", flush=True); break
            try:
                pg.goto(r["job_url"], wait_until="domcontentloaded", timeout=45000); pg.wait_for_selector('[data-automation="jobAdDetails"]', timeout=12000)
                r["description"] = pg.inner_text('[data-automation="jobAdDetails"]').strip()
            except Exception: r["description"] = ""
            time.sleep(a.delay)
        if not rows: print("[kosong]", kw, "(tanpa hasil atau terhenti anti-bot; berkas tidak dibuat)", flush=True); continue
        df = pd.DataFrame(rows)
        if "description" not in df or (df["description"].fillna("").str.len() > 300).sum() == 0:
            print("[kosong]", kw, "(deskripsi tidak terambil; berkas tidak dibuat)", flush=True); continue
        df["scraped_at"] = dt.datetime.now().isoformat(timespec="seconds")
        df.to_csv(f, index=False, encoding="utf-8"); print(f"[ok] {kw:28s} {len(df):4d} baris, deskripsi terisi {(df.description.str.len()>300).sum()} -> {f.name}", flush=True)
    b.close()
