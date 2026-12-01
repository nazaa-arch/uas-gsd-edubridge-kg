"""Ekstraksi skill dari lowongan (requires_skill) dan mata kuliah (teaches_skill).

Keluaran (data/processed/):
  nodes_skill.csv, edges_job_skill.csv, edges_course_skill_pilot.csv, skill_audit_*.csv
"""
import json, re
from pathlib import Path
import pandas as pd
from taxonomy import TAXONOMY

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data/processed"; RAW = ROOT / "data/raw/final"

# --- node skill ---
skills = pd.DataFrame([{"skill_id": f"SK{i+1:03d}", "skill_name": n, "skill_category": c, "skill_kind": k} for i, (n, c, _, k) in enumerate(TAXONOMY)])
skills.to_csv(PROC / "nodes_skill.csv", index=False, encoding="utf-8")
RX = {n: re.compile(r"(?<![a-z0-9+#])(?:" + p + r")(?![a-z0-9])", re.I) for n, _, p, _ in TAXONOMY}
SID = dict(zip(skills.skill_name, skills.skill_id))


def hits(text):
    """Skill -> jumlah kemunculan di teks."""
    text = str(text)
    out = {}
    for n, rx in RX.items():
        c = len(rx.findall(text))
        if c: out[n] = c
    return out


# --- penentuan is_mandatory dari struktur deskripsi ---
OPT = re.compile(r"nice to have|good to have|plus\b|preferred|advantage|bonus|added value|diutamakan|menjadi nilai tambah|nilai tambah|optional|desirable|a plus", re.I)
REQ = re.compile(r"requirement|qualification|kualifikasi|persyaratan|must have|you have|what you.?ll bring|skills? (?:&|and) experience|yang kami cari|syarat|minimum|what we.?re looking for|your profile|required", re.I)
RESP = re.compile(r"responsibilit|tanggung jawab|what you.?ll do|job description|deskripsi pekerjaan|your role|tugas|about the role|key duties|scope", re.I)


def job_edges(job_id, desc):
    mand, seen = {}, {}
    state = "req"  # default: anggap wajib
    for line in str(desc).replace("\\n", "\n").split("\n"):
        s = line.strip()
        if not s: continue
        is_head = len(s) < 80 and not s.endswith(".") and (s.endswith(":") or s.isupper() or s.startswith(("*", "#")) or len(s.split()) <= 6)
        if is_head:
            if OPT.search(s): state = "opt"
            elif REQ.search(s): state = "req"
            elif RESP.search(s): state = "resp"
        line_state = "opt" if OPT.search(s) and not is_head else state
        for n, c in hits(s).items():
            seen[n] = seen.get(n, 0) + c
            mand[n] = mand.get(n, False) or (line_state != "opt")
    return [{"job_id": job_id, "skill_id": SID[n], "relation_type": "requires_skill", "is_mandatory": int(mand[n]), "mention_count": seen[n]} for n in seen]


jobs = pd.read_csv(PROC / "nodes_job_candidates.csv")
ej = pd.DataFrame([e for r in jobs.itertuples() for e in job_edges(r.job_id, r.description)])
ej.to_csv(PROC / "edges_job_skill.csv", index=False, encoding="utf-8")

per_job = ej.groupby("job_id").size().reindex(jobs.job_id, fill_value=0)
print(f"== LOWONGAN: {len(jobs)} lowongan, {len(ej)} busur requires_skill, rata-rata {per_job.mean():.1f} skill/lowongan (median {per_job.median():.0f})")
print(f"   lowongan tanpa skill: {(per_job == 0).sum()} | skill terpakai: {ej.skill_id.nunique()}/{len(skills)} | wajib: {ej.is_mandatory.mean():.0%}")
top = ej.groupby("skill_id").size().sort_values(ascending=False).head(15)
print("   15 skill teratas (jumlah lowongan):", ", ".join(f"{skills.set_index('skill_id').skill_name[i]} {c}" for i, c in top.items()))
(ej.merge(skills, on="skill_id").groupby("skill_name").agg(n_jobs=("job_id", "nunique")).sort_values("n_jobs", ascending=False)).to_csv(PROC / "skill_audit_demand.csv", encoding="utf-8")

# --- pilot MK: ITS (silabus) + ITERA (nama) ---
rows = []
its = pd.read_csv(RAW / "kurikulum/its_silabus_text.csv")
for r in its.itertuples():
    body = re.split(r"(?i)deskripsi mata kuliah|course description", str(r.silabus_text), maxsplit=1)
    body = body[1] if len(body) > 1 else str(r.silabus_text)  # buang kop surat ("DEPARTEMEN STATISTIKA ...")
    name_h, txt_h = hits(r.course_name), hits(body)
    for n in set(name_h) | {k for k, v in txt_h.items() if v >= 2}:  # silabus: minimal 2 sebutan, hindari frasa generik
        w = 1.0 if n in name_h else (0.8 if txt_h[n] >= 4 else 0.6)
        rows.append({"univ": "ITS", "course_code": r.course_code, "course_name": r.course_name, "skill_id": SID[n], "skill_name": n, "relation_type": "teaches_skill",
                     "confidence_weight": w, "match_source": "nama" if n in name_h else "silabus"})
itera = json.load(open(RAW / "kurikulum/itera_courses_api.json", encoding="utf-8"))
itera = list(itera.values())[0]
for c in itera:
    for n in hits(c["id"] + " | " + c["en"]):
        rows.append({"univ": "ITERA", "course_code": c["code"], "course_name": c["id"], "skill_id": SID[n], "skill_name": n, "relation_type": "teaches_skill",
                     "confidence_weight": 1.0, "match_source": "nama"})
ec = pd.DataFrame(rows); ec.to_csv(PROC / "edges_course_skill_pilot.csv", index=False, encoding="utf-8")
for u, n_c in (("ITS", len(its)), ("ITERA", len(itera))):
    g = ec[ec.univ == u]; k = g.course_code.nunique()
    print(f"== MK {u}: {n_c} MK, {k} punya skill ({k/n_c:.0%}), {len(g)} busur, rata-rata {len(g)/n_c:.1f}/MK")
print("   ITS busur dari silabus vs nama:", ec[ec.univ == "ITS"].match_source.value_counts().to_dict())
