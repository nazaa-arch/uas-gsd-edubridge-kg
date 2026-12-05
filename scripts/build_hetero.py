"""Bangun objek PyG HeteroData dari 7 CSV (sesuai desain proposal) + statistik validasi graf.
Keluaran: data/graph/hetero_graph.pt, data/graph/graph_stats.json
Fitur: Program_Studi = embedding ID (dilatih, tanpa x) | Mata_Kuliah 388 | Job_Role 393 | Skill 390 (SBERT multilingual 384-d + fitur tabular)
Parameter co_occurs_with: MIN_COUNT dan PMI_MIN di bawah."""
import json, math, sys
from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd, torch
from torch_geometric.data import HeteroData
import torch_geometric.transforms as T

ROOT = Path(__file__).resolve().parent.parent; P = ROOT / "data/processed"; G = ROOT / "data/graph"; G.mkdir(exist_ok=True)
MODEL = "paraphrase-multilingual-MiniLM-L12-v2"; MIN_COUNT, PMI_MIN = 5, 0.0
# Varian fitur Skill untuk ablasi: --skill-feat=text_cat (bawaan, 390-d) | cat (hanya kategori one-hot, 6-d) | id (tanpa fitur; node_id untuk embedding yang dilatih)
SKILL_FEAT = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--skill-feat=")), "text_cat"); assert SKILL_FEAT in ("text_cat", "cat", "id"), SKILL_FEAT
SUF = "" if SKILL_FEAT == "text_cat" else f"_skill-{SKILL_FEAT}"  # varian tidak menimpa berkas bawaan

uni, crs, job, sk = [pd.read_csv(P / f) for f in ("nodes_university.csv", "nodes_course.csv", "nodes_job.csv", "nodes_skill.csv")]
ecs, ejs, epr = [pd.read_csv(P / f) for f in ("edges_course_skill.csv", "edges_job_skill.csv", "edges_course_prereq.csv")]

# ---------- embedding teks ----------
from sentence_transformers import SentenceTransformer
st = SentenceTransformer(MODEL)
emb = lambda texts: torch.tensor(st.encode(list(texts), batch_size=32, show_progress_bar=False, normalize_embeddings=True), dtype=torch.float)
trunc = lambda s, n: str(s)[:n] if isinstance(s, str) else ""
crs_text = (crs.course_name + ". " + crs.name_en.fillna("") + ". " + crs.description_text.map(lambda s: trunc(s, 1200))).str.strip()
job_text = (job.job_title + ". " + job.description_text.map(lambda s: trunc(s, 1500))).str.strip()
Xc_t, Xj_t, Xs_t = emb(crs_text), emb(job_text), emb(sk.skill_name)

# ---------- fitur tabular ----------
def onehot(series, cats): return torch.tensor([[1.0 if v == c else 0.0 for c in cats] for v in series], dtype=torch.float)
def norm_imputed(s, lo, hi):  # nilai hilang diimputasi median, lalu skala ke 0-1
    s = pd.to_numeric(s, errors="coerce"); return torch.tensor(((s.fillna(s.median()) - lo) / (hi - lo)).clip(0, 1).values, dtype=torch.float).unsqueeze(1)
CATS_C, CATS_R = ["Wajib", "Pilihan"], ["DS", "DA", "DE", "MLE", "BI"]; CATS_S, CATS_K = ["Intern", "Junior", "Mid", "Senior"], ["Programming", "ML/AI", "Data Eng", "Stats/Math", "BI/Viz", "MLOps/Cloud"]
Xc = torch.cat([Xc_t, norm_imputed(crs.semester, 1, 8), norm_imputed(crs.sks, 0, 6), onehot(crs.category, CATS_C)], 1)
Xj = torch.cat([Xj_t, onehot(job.role_cluster, CATS_R), onehot(job.seniority_level, CATS_S)], 1)
Xs = {"text_cat": lambda: torch.cat([Xs_t, onehot(sk.skill_category, CATS_K)], 1), "cat": lambda: onehot(sk.skill_category, CATS_K), "id": lambda: None}[SKILL_FEAT]()

# ---------- indeks ----------
ix = lambda ids: {v: i for i, v in enumerate(ids)}
U, C, J, S = ix(uni.univ_id), ix(crs.course_id), ix(job.job_id), ix(sk.skill_id)
d = HeteroData()
d["program_studi"].num_nodes = len(uni); d["program_studi"].node_id = torch.arange(len(uni))  # fitur = Embedding(n, 64) dilatih di model
d["mata_kuliah"].x, d["job_role"].x = Xc, Xj
if Xs is not None: d["skill"].x = Xs
else: d["skill"].num_nodes = len(sk); d["skill"].node_id = torch.arange(len(sk))  # varian id: fitur = Embedding(115, dim) dilatih di model
ei = lambda a, b: torch.tensor([a, b], dtype=torch.long)
d["program_studi", "memiliki_mk", "mata_kuliah"].edge_index = ei([U[u] for u in crs.univ_id], [C[c] for c in crs.course_id])
d["mata_kuliah", "teaches_skill", "skill"].edge_index = ei([C[c] for c in ecs.course_id], [S[s] for s in ecs.skill_id])
d["mata_kuliah", "teaches_skill", "skill"].edge_attr = torch.tensor(ecs.confidence_weight.values, dtype=torch.float).unsqueeze(1)
d["job_role", "requires_skill", "skill"].edge_index = ei([J[j] for j in ejs.job_id], [S[s] for s in ejs.skill_id])
d["job_role", "requires_skill", "skill"].edge_attr = torch.tensor(ejs.is_mandatory.values, dtype=torch.float).unsqueeze(1)
d["mata_kuliah", "prerequisite_of", "mata_kuliah"].edge_index = ei([C[a] for a in epr.source_course_id], [C[b] for b in epr.target_course_id])

# ---------- co_occurs_with (dari lowongan saja; PMI) ----------
N = len(job); per_job = ejs.groupby("job_id").skill_id.apply(lambda x: sorted(set(x))); n_s = Counter(s for l in per_job for s in l); n_p = Counter(p for l in per_job for p in combinations(l, 2))
co = [(a, b, c, math.log((c / N) / ((n_s[a] / N) * (n_s[b] / N)))) for (a, b), c in n_p.items() if c >= MIN_COUNT]; co = [x for x in co if x[3] > PMI_MIN]
src = [S[a] for a, b, *_ in co] + [S[b] for a, b, *_ in co]; dst = [S[b] for a, b, *_ in co] + [S[a] for a, b, *_ in co]  # simetris: kedua arah
d["skill", "co_occurs_with", "skill"].edge_index = ei(src, dst); d["skill", "co_occurs_with", "skill"].edge_attr = torch.tensor([x[3] for x in co] * 2, dtype=torch.float).unsqueeze(1)

# ---------- busur balik rev_* (kecuali co_occurs_with yang sudah simetris) ----------
co_store = d["skill", "co_occurs_with", "skill"]; keep = (co_store.edge_index.clone(), co_store.edge_attr.clone()); del d["skill", "co_occurs_with", "skill"]
# prerequisite_of (MK->MK): ToUndirected menggabungkan arah balik ke relasi yang sama dan menghilangkan arah. Pisahkan eksplisit supaya ada rev_prerequisite_of.
pre = d["mata_kuliah", "prerequisite_of", "mata_kuliah"].edge_index.clone(); del d["mata_kuliah", "prerequisite_of", "mata_kuliah"]
d = T.ToUndirected()(d)
d["skill", "co_occurs_with", "skill"].edge_index, d["skill", "co_occurs_with", "skill"].edge_attr = keep
d["mata_kuliah", "prerequisite_of", "mata_kuliah"].edge_index = pre; d["mata_kuliah", "rev_prerequisite_of", "mata_kuliah"].edge_index = pre.flip(0)

torch.save(d, G / f"hetero_graph{SUF}.pt")

# ---------- validasi statistik ----------
def deg(n, idx, size): return np.bincount(idx.numpy(), minlength=size)
stats = {"node": {k: int(d[k].num_nodes) for k in d.node_types}, "edge": {"|".join(k): int(d[k].edge_index.shape[1]) for k in d.edge_types},
         "fitur_dim": {"program_studi": "embedding ID dilatih (64-d)", "mata_kuliah": int(Xc.shape[1]), "job_role": int(Xj.shape[1]), "skill": int(Xs.shape[1]) if Xs is not None else "embedding ID dilatih"},
         "jumlah_tipe_relasi": len(d.edge_types)}
ts = d["mata_kuliah", "teaches_skill", "skill"].edge_index; rs = d["job_role", "requires_skill", "skill"].edge_index
sd_course, sd_job = deg(0, ts[0], len(crs)), deg(0, rs[0], len(job)); sd_t, sd_r = deg(0, ts[1], len(sk)), deg(0, rs[1], len(sk))
stats["sparsity"] = {"MK x Skill": round(1 - ts.shape[1] / (len(crs) * len(sk)), 4), "Job x Skill": round(1 - rs.shape[1] / (len(job) * len(sk)), 4)}
stats["tanpa_busur"] = {"mata_kuliah_tanpa_skill": int((sd_course == 0).sum()), "job_tanpa_skill": int((sd_job == 0).sum()), "skill_tanpa_course_maupun_job": int(((sd_t + sd_r) == 0).sum()),
                         "skill_hanya_di_job_bukan_course": int(((sd_t == 0) & (sd_r > 0)).sum()), "skill_hanya_di_course_bukan_job": int(((sd_t > 0) & (sd_r == 0)).sum())}
stats["derajat_skill_total"] = {"min": int((sd_t + sd_r).min()), "median": float(np.median(sd_t + sd_r)), "maks": int((sd_t + sd_r).max()), "top5": [(sk.skill_name[i], int((sd_t + sd_r)[i])) for i in np.argsort(-(sd_t + sd_r))[:5]]}
stats["co_occurs"] = {"jumlah_pasangan": len(co), "MIN_COUNT": MIN_COUNT, "PMI_MIN": PMI_MIN, "simetris": bool(torch.equal(keep[0][0, :len(co)], keep[0][1, len(co):]))}
stats["mk_per_prodi"] = crs.groupby("univ_id").size().to_dict(); stats["nan_di_fitur"] = {"mata_kuliah": bool(torch.isnan(Xc).any()), "job_role": bool(torch.isnan(Xj).any()), "skill": bool(torch.isnan(Xs).any()) if Xs is not None else False}
stats["model_teks"] = MODEL; stats["skill_feat"] = SKILL_FEAT
(G / f"graph_stats{SUF}.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8"); print(json.dumps(stats, ensure_ascii=False, indent=1))
