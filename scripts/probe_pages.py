import sys, json, re
from playwright.sync_api import sync_playwright
urls = {"itera":"https://sd.itera.ac.id/akademik/mata-kuliah",
 "unesa":"https://sindig.unesa.ac.id/kurikulum/s1-sains-data",
 "unair":"https://smart.unair.ac.id/kurikulum/teknologi-maju-dan-multidisiplin/teknologi-sains-data",
 "ipb":"https://panduansupport.ipb.ac.id/KurikulumMultistrata/Kurikulum/S1?prodi=1045&kurikulum=k2025&lang=id-ID"}
with sync_playwright() as p:
    b = p.chromium.launch()
    for n,u in urls.items():
        pg = b.new_page(); xs=[]
        pg.on("response", lambda r: xs.append((r.status, r.url, r.headers.get("content-type",""))) if "json" in r.headers.get("content-type","") else None)
        try:
            pg.goto(u, wait_until="networkidle", timeout=45000)
            t = pg.inner_text("body")
            print(f"== {n}: teks={len(t)} json_resp={len(xs)} kata_kunci={[k for k in ['Deskripsi','CPMK','RPS','Silabus','Capaian'] if k.lower() in t.lower()]}")
            for x in xs[:6]: print("   ", x[0], x[1][:130])
        except Exception as e: print("ERR", n, type(e).__name__, str(e)[:100])
        pg.close()
    b.close()
