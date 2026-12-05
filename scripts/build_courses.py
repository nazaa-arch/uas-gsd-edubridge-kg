"""Bangun nodes_university, nodes_course, edges_course_skill, edges_course_prereq dari 6 kurikulum.

Masukan : data/raw/final/kurikulum/* (hasil scripts/consolidate_raw.py)
Keluaran: data/processed/{nodes_university,nodes_course,edges_course_skill,edges_course_prereq,courses_excluded}.csv
"""
import difflib, json, re
from pathlib import Path
import pandas as pd
from taxonomy import TAXONOMY

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data/raw/final/kurikulum"; KUR = ROOT / "data/raw/final/kurikulum"; PROC = ROOT / "data/processed"
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
rd = lambda f, **k: pd.read_csv(CSV / f, encoding="utf-8-sig", **k)

UNIV = [("U01", "UNESA", "Universitas Negeri Surabaya", "S1 Sains Data", 2026), ("U02", "ITS", "Institut Teknologi Sepuluh Nopember", "S1 Sains Data", 2023),
        ("U03", "UNAIR", "Universitas Airlangga", "S1 Teknologi Sains Data", 2025), ("U04", "IPB", "IPB University", "S1 Statistika dan Sains Data", 2025),
        ("U05", "UPN", "UPN Veteran Jawa Timur", "S1 Sains Data", 2022), ("U06", "ITERA", "Institut Teknologi Sumatera", "S1 Sains Data", 2025),
        ("U07", "UNS", "Universitas Sebelas Maret", "S1 Sains Data", 2023), ("U08", "UT", "Universitas Terbuka", "S1 Sains Data", 2024),
        ("U09", "UIN Salatiga", "UIN Salatiga", "S1 Sains Data", 2023),
        ("U10", "UB", "Universitas Brawijaya", "S1 Sains Data", None), ("U11", "Telkom Surabaya", "Telkom University Kampus Surabaya", "S1 Sains Data", None),
        ("U12", "Telkom Bandung", "Telkom University", "S1 Sains Data", None)]  # tahun kurikulum UB/Telkom tidak tertera di sumber
UID = {u[1]: u[0] for u in UNIV}


def sem(x):
    """'SEMESTER: IV' / 'Semester 3' / 'V/VI/VII' / '5' -> int; rentang -> batas bawah; tak ada -> None."""
    t = re.findall(r"\b(VIII|VII|VI|IV|V|III|II|I|\d)\b", str(x).upper().replace("SEMESTER", ""))
    vals = [ROMAN.get(v, int(v) if v.isdigit() else None) for v in t]
    vals = [v for v in vals if v and 1 <= v <= 8]
    return min(vals) if vals else None


def clean_name(s):
    s = re.sub(r"\\?\*+", "", str(s)); s = re.sub(r"\[.*?\]|\(SDS\)|\(FDS\)|\(MDS\)", "", s)
    return re.sub(r"\s+", " ", s).strip(" -")


# ---------- parser per kampus -> kolom baku ----------
def p_its():
    d = rd("kurikulum_its.csv"); d.columns = ["Semester", "No", "code", "name", "sks"]; d["semester"] = d.Semester.map(sem)
    d = d.sort_values("semester", na_position="last").drop_duplicates("code", keep="first")  # baris ber-semester didahulukan
    d["category"] = d.semester.map(lambda s: "Wajib" if pd.notna(s) else "Pilihan"); d["name_en"] = ""
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_unesa():
    d = rd("kurikulum_unesa.csv"); d.columns = ["Kategori", "Semester", "name", "sks"]
    d["category"] = d.Kategori.map(lambda k: "Wajib" if k == "Wajib" else "Pilihan"); d["semester"] = d.apply(lambda r: sem(r.Semester) if r.Kategori == "Wajib" else None, axis=1)
    d["code"] = [f"{i+1:03d}" for i in range(len(d))]; d["name_en"] = ""   # UNESA tidak punya kode MK
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_unair():
    d = rd("kurikulum_unair.csv"); d.columns = ["Semester", "code", "name", "Tahun", "sks"]; d["semester"] = d.Semester.map(sem)
    d["sks"] = d.sks.replace(0, None)  # SKS 0 = data hilang, bukan nol SKS
    d["category"] = "Wajib"; d["name_en"] = ""  # kategori tidak tersedia -> default Wajib (dicatat di DATA_CARD)
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_ipb():
    d = rd("kurikulum_ipb.csv"); d.columns = ["No", "code", "name", "SKS", "prasyarat", "semester", "Kat"]
    d["sks"] = d.SKS.str.extract(r"^(\d+)")[0].astype(float); d["semester"] = d.semester.map(sem); d["name_en"] = ""
    d["category"] = d.Kat.map(lambda k: "Pilihan" if "In-depth" in k else "Wajib")
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_upn():
    d = rd("kurikulum_upnvjatim.csv"); d.columns = ["Kat", "Semester", "code", "name", "name_en", "kode_lama", "teori", "praktik", "sks", "prasyarat", "rekog"]
    d = d[~d.Kat.isin(["Soft Skills & Free Form", "MBKM Universitas", "Soft Skills"])]
    d["semester"] = d.Semester.map(sem); d["category"] = d.Kat.map(lambda k: "Pilihan" if k == "Pilihan" else "Wajib")
    d["sks"] = pd.to_numeric(d.sks, errors="coerce"); d["name_en"] = d.name_en.fillna("")
    return d[["code", "name", "name_en", "semester", "sks", "category", "prasyarat"]]


def p_itera():
    api = list(json.load(open(KUR / "itera_courses_api.json", encoding="utf-8")).values())[0]
    d = pd.DataFrame([{"code": c["code"], "name": c["id"], "name_en": c["en"], "sks": c["credits"], "group": c["group"], "semester": c["semester"], "elective": c["elective"]} for c in api])
    # elektif ITERA tercatat semester 8 di sumber; kelompok S5/S6/S7 menunjukkan semester penawaran sebenarnya
    d["semester"] = d.apply(lambda r: int(r.group[1]) if re.fullmatch(r"S[567]", r.group) else r.semester, axis=1)
    d["category"] = d.elective.map(lambda e: "Pilihan" if e else "Wajib")
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_uns():
    d = pd.read_csv(KUR / "kurikulum_uns.csv").rename(columns={"nama": "name"}); d["semester"] = d.tabel.map(sem)
    d["code"] = [f"{i+1:03d}" for i in range(len(d))]; d["name_en"] = ""; d["category"] = "Wajib"  # tabel situs hanya memuat MK wajib (117 SKS); 27 SKS pilihan tidak dirinci
    d["sks"] = pd.to_numeric(d.sks, errors="coerce"); d["prasyarat"] = d.prasyarat.fillna("")
    return d[["code", "name", "name_en", "semester", "sks", "category", "prasyarat"]]


def p_ut():
    d = pd.read_csv(KUR / "kurikulum_ut.csv").rename(columns={"code": "code", "name": "name"}); d["name_en"] = ""
    d["category"] = d.elektif_bintang.map(lambda b: "Pilihan" if b else "Wajib")  # tanda * di katalog = mata kuliah pilihan/paket pilihan
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def p_uin():
    d = pd.read_csv(KUR / "kurikulum_uin_salatiga.csv"); d["name"] = d.name.str.replace(r"^\d+\s+[A-Z]{3}\w{5}\s+", "", regex=True); d["name_en"] = ""
    d["category"] = d.code.map(lambda c: "Pilihan" if c.startswith("TIK620") or re.search(r"\d[A-C]\d$", c) else "Wajib")  # TIK620xx = pilihan fakultas; kode ber-huruf = pilihan prodi
    return d[["code", "name", "name_en", "semester", "sks", "category"]]


def _simple(fn):  # CSV hasil parse_ub_telkom.py: semester,name,(name_en),sks,category
    d = pd.read_csv(KUR / fn); d["code"] = [f"{i+1:03d}" for i in range(len(d))]
    if "name_en" not in d: d["name_en"] = ""
    d["name_en"] = d.name_en.fillna(""); return d[["code", "name", "name_en", "semester", "sks", "category"]]


PARSERS = {"UNESA": p_unesa, "ITS": p_its, "UNAIR": p_unair, "IPB": p_ipb, "UPN": p_upn, "ITERA": p_itera, "UNS": p_uns, "UT": p_ut, "UIN Salatiga": p_uin,
           "UB": lambda: _simple("kurikulum_ub.csv"), "Telkom Surabaya": lambda: _simple("kurikulum_telkom_surabaya.csv"),
           "Telkom Bandung": lambda: pd.read_csv(KUR / "kurikulum_telkom_bandung.csv").assign(name_en="")[["code", "name", "name_en", "semester", "sks", "category"]]}

# ---------- penyaring ----------
PLACEHOLDER = re.compile(r"pilih salah satu|^(mata kuliah )?(pilihan|elective)\b|mk pilihan|^pilihan \d|soft ?skills?\b|mata kuliah pengayaan|wajib tambahan|xxxx|--$|^mbkm (studi|magang)", re.I)
GENERAL = re.compile(r"\bagama\b|pancasila|kewarganegaraan|bahasa indonesia|bahasa inggris|\benglish\b|bela negara|kepemimpinan|leadership|kewirausahaan|entrepreneur|teknopreneur|"
                     r"sosiologi|ekonomi dasar|pendidikan jasmani|pola hidup sehat|studium generale|literasi digital|konservasi|pertanian inovatif|kepercayaan|\bbiologi|\bkimia|\bfisika|"
                     r"logika dan pemikiran|pengembangan diri|inovasi dan kolaborasi|data dan pustaka|kolaborasi keilmuan|transformasi keberlanjutan|karier|berpikir (kritis|kreatif)|manajemen event|"
                     r"etika profesi|tata tulis ilmiah|^komunikasi|kuliah kerja nyata|\bkkn\b|mbkm|integritas dan pendidikan|manajemen diri|sains kognitif|pengantar teknologi maju|belajar di era digital|pemberdayaan masyarakat|pendidikan karakter|wawasan global tik|pengabdian kepada masyarakat|\bkknt\b|komunikasi dan inisiasi|al-quran|wasathiyah|ilmu tauhid|\bfiqh|akhlak tasawuf|bahasa arab|sinematografi|desain grafis|praktikum pengabdian|digital marketing|literasi digital kritis|"
                     r"kuliah kerja nyata tematik", re.I)
ADMIN = re.compile(r"tugas akhir|skripsi|\bmagang\b|kerja praktik|praktik kerja lapangan|praktik lapang|kolokium|^seminar|ujian komprehensif|proposal|capstone|internship|studi independen|"
                   r"pengalaman industri|praktik dunia usaha|studi lapangan|metodologi penelitian|metode penelitian|topik khusus|kapita selekta", re.I)

rows, excl = [], []
for u, fn in PARSERS.items():
    d = fn().copy(); d["univ"] = u
    for r in d.itertuples():
        nm = clean_name(r.name)
        reason = ("placeholder" if PLACEHOLDER.search(nm) or "XX" in str(r.code).upper() else "umum (tanpa hard skill)" if GENERAL.search(nm)
                  else "administratif/praktik/tugas akhir" if ADMIN.search(nm) else None)
        rec = dict(univ=u, univ_id=UID[u], course_code=str(r.code), course_name=nm, name_en=clean_name(r.name_en) if str(r.name_en) not in ("", "nan") else "",
                   semester=r.semester, sks=r.sks, category=r.category, prasyarat=getattr(r, "prasyarat", ""))
        (excl if reason else rows).append({**rec, "reason": reason} if reason else rec)
cn = pd.DataFrame(rows).drop_duplicates(["univ_id", "course_code"]).reset_index(drop=True)
cn["course_id"] = cn.univ_id + "-" + cn.course_code
cn["sks"] = pd.to_numeric(cn.sks, errors="coerce")

# ---------- description_text: silabus ITS + CPMK ITERA ----------
desc = {}
for r in pd.read_csv(KUR / "its_silabus_text.csv").itertuples():
    t = str(r.silabus_text); parts = re.split(r"(?i)deskripsi mata kuliah|course description", t, maxsplit=1)
    desc[f"U02-{r.course_code}"] = (parts[1] if len(parts) > 1 else t).strip()[:2500]
for c in json.load(open(KUR / "itera_course_detail.json", encoding="utf-8")):
    desc[f"U06-{c['code']}"] = " ".join(o["description"] for o in c.get("courseOutcomes", []))
# UPN: bagian "DESKRIPSI SINGKAT MK" dari 20 RPS publik (folder Drive resmi prodi); kode dari nama berkas, atau peta nama bila tak ada kode
UPN_NAME2CODE = {"matematika sains data i -": "SD211101", "matematika sains data ii": "SD211106", "aljabar linier": "SD211112", "statistika regresi": "SD211114", "statistika multivariat": "SD211119"}
for r in json.load(open(KUR / "upn_rps_text.json", encoding="utf-8")):
    m = re.search(r"SD\d{6}", r["file"]); code = m.group(0) if m else next((c for k, c in UPN_NAME2CODE.items() if k in r["file"].lower()), None)
    s = re.search(r"(?i)deskripsi singkat mk", r["text"])
    if code and s: desc[f"U05-{code}"] = r["text"][s.end():s.end() + 1500].strip()
uns = json.load(open(KUR / "uns_deskripsi.json", encoding="utf-8"))  # deskripsi per MK dari situs prodi UNS
for r in cn[cn.univ == "UNS"].itertuples():
    if r.course_name.lower() in uns: desc[r.course_id] = uns[r.course_name.lower()]["text"]
cn["description_text"] = cn.course_id.map(desc).fillna(""); cn["description_source"] = cn.course_id.map(lambda i: ("rps_asli" if i.startswith("U05") else "situs_prodi" if i.startswith("U07") else "silabus_asli") if i in desc else "")

# ---------- ekstraksi teaches_skill ----------
RX = {n: re.compile(r"(?<![a-z0-9+#])(?:" + p + r")(?![a-z0-9])", re.I) for n, _, p, _ in TAXONOMY}
sk = pd.read_csv(PROC / "nodes_skill.csv"); SID = dict(zip(sk.skill_name, sk.skill_id))
hits = lambda t: {n: len(rx.findall(str(t))) for n, rx in RX.items() if rx.search(str(t))}
# Skill luas yang tidak diambil dari deskripsi/silabus. Audit gold set (penilai Sandi, 45 pasangan silabus): ketepatan label silabus hanya 53%,
# dan kesalahan terkumpul pada kata umum yang disebut sambil lalu (mis. "big data", "pemrograman", "matriks", "graf" di Matematika Diskrit).
# Skill ini tetap diambil bila muncul di NAMA MK (ketepatan 93%). Skill spesifik/alat (Python, Hadoop, Spark, ...) tetap boleh dari deskripsi.
DESC_SKIP = {"Big Data", "Pemrograman", "Aljabar Linear", "Kalkulus", "Graph / Knowledge Graph", "Software Engineering", "Cloud Computing",
             "Regresi", "SAS/SPSS", "Analisis Multivariat", "Analisis Spasial", "Struktur Data dan Algoritma"}
es = []
for r in cn.itertuples():
    nh, th = hits(r.course_name + " | " + r.name_en), hits(r.description_text)
    for n in set(nh) | {k for k, v in th.items() if v >= 2 and k not in DESC_SKIP}:
        w = 1.0 if n in nh else (0.8 if th[n] >= 4 else 0.6)
        es.append({"course_id": r.course_id, "skill_id": SID[n], "relation_type": "teaches_skill", "confidence_weight": w, "match_source": "nama" if n in nh else "silabus"})
es = pd.DataFrame(es).sort_values(["course_id", "skill_id"]).reset_index(drop=True)  # urut deterministik (iterasi set string tidak stabil antar proses)

# ---------- prasyarat ----------
def nrm(s): return re.sub(r"[^a-z0-9 ]", "", str(s).lower().replace("linier", "linear")).strip()
pre = []
for u in cn.univ.unique():
    g = cn[cn.univ == u]; names = {}
    for r in g.itertuples():
        for nm in (r.course_name, r.name_en):
            if nm: names[nrm(nm)] = r.course_id
    for r in g.itertuples():
        for part in re.split(r",|;| dan (?=[A-Z])", str(r.prasyarat)) if str(r.prasyarat) not in ("nan", "") else []:
            m = difflib.get_close_matches(nrm(part), list(names), n=1, cutoff=0.88)
            if m and names[m[0]] != r.course_id: pre.append({"source_course_id": names[m[0]], "target_course_id": r.course_id, "relation_type": "prerequisite_of"})
for c in json.load(open(KUR / "itera_course_detail.json", encoding="utf-8")):
    for p in c.get("prerequisites", []):
        if f"U06-{p['code']}" in set(cn.course_id): pre.append({"source_course_id": f"U06-{p['code']}", "target_course_id": f"U06-{c['code']}", "relation_type": "prerequisite_of"})
pre = pd.DataFrame(pre).drop_duplicates().sort_values(["source_course_id", "target_course_id"]).reset_index(drop=True)

# ---------- simpan ----------
PROC.mkdir(exist_ok=True)
pd.DataFrame([{"univ_id": a, "univ_name": c, "prodi_name": d, "curriculum_year": e, "univ_short": b} for a, b, c, d, e in UNIV]).to_csv(PROC / "nodes_university.csv", index=False, encoding="utf-8")
cn[["course_id", "univ_id", "course_code", "course_name", "name_en", "semester", "sks", "category", "description_text", "description_source"]].to_csv(PROC / "nodes_course.csv", index=False, encoding="utf-8")
es.to_csv(PROC / "edges_course_skill.csv", index=False, encoding="utf-8"); pre.to_csv(PROC / "edges_course_prereq.csv", index=False, encoding="utf-8")
pd.DataFrame(excl)[["univ", "course_code", "course_name", "reason"]].to_csv(PROC / "courses_excluded.csv", index=False, encoding="utf-8")

# ---------- laporan ----------
ex = pd.DataFrame(excl); per = es.groupby("course_id").size()
print(f"MK dipakai: {len(cn)} | dikecualikan: {len(ex)} ({ex.reason.value_counts().to_dict()})")
t = cn.groupby("univ").agg(mk=("course_id", "size"), sks_hilang=("sks", lambda x: x.isna().sum()), sem_hilang=("semester", lambda x: x.isna().sum()), pilihan=("category", lambda x: (x == "Pilihan").sum()), silabus=("description_source", lambda x: (x != "").sum()))
t["punya_skill"] = cn.assign(n=cn.course_id.map(per).fillna(0)).groupby("univ").n.apply(lambda x: (x > 0).sum()); t["busur"] = cn.assign(n=cn.course_id.map(per).fillna(0)).groupby("univ").n.sum().astype(int)
print(t.loc[["UNESA", "ITS", "UNAIR", "IPB", "UPN", "ITERA", "UNS", "UT", "UIN Salatiga", "UB", "Telkom Surabaya", "Telkom Bandung"]].to_string())
print(f"\nTOTAL busur teaches_skill: {len(es)} | MK punya >=1 skill: {(per>0).sum()}/{len(cn)} ({(per>0).mean()*len(per)/len(cn):.0%}) | rata-rata skill/MK: {len(es)/len(cn):.2f} | skill terpakai: {es.skill_id.nunique()}/{len(sk)}")
print(f"Busur prasyarat: {len(pre)} | kategori: {cn.category.value_counts().to_dict()}")
