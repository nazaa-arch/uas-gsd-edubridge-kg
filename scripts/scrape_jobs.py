"""Scrape lowongan Data/AI Indonesia dengan python-jobspy.

Pemakaian:
    python scripts/scrape_jobs.py --results 100 --sites linkedin indeed
    python scripts/scrape_jobs.py --test            # uji kecil: 1 keyword, 10 hasil

Keluaran: data/raw/naza/jobs/jobs_<site>_<keyword>_<tanggal>.csv (satu berkas per kombinasi,
supaya kalau satu portal gagal, hasil lain tetap aman).
"""
import argparse
import datetime as dt
import re
import time
from pathlib import Path

import pandas as pd
from jobspy import scrape_jobs

KEYWORDS = [
    "Data Scientist",
    "Data Analyst",
    "Data Engineer",
    "Machine Learning Engineer",
    "AI Engineer",
    "Business Intelligence",
]
OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "naza" / "jobs"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=int, default=100, help="hasil per (site, keyword)")
    ap.add_argument("--sites", nargs="+", default=["linkedin", "indeed"])
    ap.add_argument("--hours-old", type=int, default=24 * 45)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--keywords", nargs="+", default=None, help="ganti daftar kata kunci (mis. magang/intern)")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    keywords = KEYWORDS[:1] if args.test else (args.keywords or KEYWORDS)
    n = 10 if args.test else args.results
    today = dt.date.today().isoformat()

    for kw in keywords:
        for site in args.sites:
            f = OUT / f"jobs_{site}_{slug(kw)}_{today}.csv"
            if f.exists():
                print(f"[skip] {f.name} sudah ada")
                continue
            try:
                df = scrape_jobs(
                    site_name=[site],
                    search_term=kw,
                    location="Indonesia",
                    country_indeed="Indonesia",
                    results_wanted=n,
                    hours_old=args.hours_old,
                    fetch_description=True,  # deskripsi penuh, wajib untuk ekstraksi skill
                    description_format="markdown",
                    verbose=1,
                )
            except Exception as e:  # satu portal gagal tidak menghentikan yang lain
                print(f"[gagal] {site} / {kw}: {e!r}")
                continue
            if df is None or df.empty:
                print(f"[kosong] {site} / {kw} (diblokir atau tanpa hasil)")
                continue
            df["search_keyword"] = kw
            df["scraped_at"] = dt.datetime.now().isoformat(timespec="seconds")
            df.to_csv(f, index=False, encoding="utf-8")
            print(f"[ok] {site:9s} {kw:28s} {len(df):4d} baris -> {f.name}")
            time.sleep(5)  # jeda sopan antar permintaan


if __name__ == "__main__":
    main()
