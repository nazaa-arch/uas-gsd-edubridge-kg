"""Exploratory Network Analysis (ENA) dan gambar pendukung laporan akhir EduBridge-KG.

Membaca 7 CSV di data/processed dan data/graph/hetero_graph.pt, lalu menulis:
  outputs/ena_ringkasan.json                    angka ENA (konektivitas, sentralitas, heterofili, sparsity)
  outputs/figures/ena_network_centrality.png    jaringan co_occurs_with + 10 simpul Skill jembatan
  outputs/figures/ontologi_edubridge_kg.png     ontologi graf dengan jumlah simpul dan busur terbaru
  outputs/figures/alur_penelitian.png           diagram alur penelitian

Jalankan dari folder repo: python scripts/ena_laporan.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import networkx as nx
import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parent.parent
P, G, OUT = ROOT / "data/processed", ROOT / "data/graph", ROOT / "outputs"
FIG = OUT / "figures"; FIG.mkdir(parents=True, exist_ok=True)
fmt = lambda x: f"{x:,}".replace(",", ".")          # 4876 -> 4.876
dec = lambda x, n=3: f"{x:.{n}f}".replace(".", ",")  # 0.1577 -> 0,158

uni = pd.read_csv(P / "nodes_university.csv"); crs = pd.read_csv(P / "nodes_course.csv")
job = pd.read_csv(P / "nodes_job.csv"); sk = pd.read_csv(P / "nodes_skill.csv")
ecs = pd.read_csv(P / "edges_course_skill.csv"); ejs = pd.read_csv(P / "edges_job_skill.csv")
ecp = pd.read_csv(P / "edges_course_prereq.csv")
data = torch.load(G / "hetero_graph.pt", weights_only=False)

name = dict(zip(sk.skill_id, sk.skill_name)); cat = dict(zip(sk.skill_id, sk.skill_category))
sk_ids = list(sk.skill_id)
co_ei = data["skill", "co_occurs_with", "skill"].edge_index.numpy()
co_pairs = {tuple(sorted((sk_ids[a], sk_ids[b]))) for a, b in co_ei.T if a != b}

# ---------- 1. Graf utuh (tak berarah) ----------
Gf = nx.Graph()
Gf.add_nodes_from(uni.univ_id); Gf.add_nodes_from(crs.course_id); Gf.add_nodes_from(job.job_id); Gf.add_nodes_from(sk.skill_id)
Gf.add_edges_from(zip(crs.univ_id, crs.course_id)); Gf.add_edges_from(zip(ecs.course_id, ecs.skill_id))
Gf.add_edges_from(zip(ejs.job_id, ejs.skill_id)); Gf.add_edges_from(zip(ecp.source_course_id, ecp.target_course_id))
Gf.add_edges_from(co_pairs)
comps = sorted(nx.connected_components(Gf), key=len, reverse=True)
iso = [n for n in Gf if Gf.degree(n) == 0]
iso_job = [n for n in iso if n.startswith("J")]; iso_sk = [name[n] for n in iso if n in name]

mk_with = set(ecs.course_id); job_with = set(ejs.job_id)
s_mk, s_job = set(ecs.skill_id), set(ejs.skill_id)
deg_mk = ecs.skill_id.value_counts(); deg_job = ejs.skill_id.value_counts()
deg_tot = (deg_mk.reindex(sk_ids, fill_value=0) + deg_job.reindex(sk_ids, fill_value=0)).sort_values(ascending=False)

# ---------- 2. Jaringan co_occurs_with ----------
Gc = nx.Graph(); Gc.add_nodes_from(sk_ids); Gc.add_edges_from(co_pairs)
Gc_act = Gc.subgraph([n for n in Gc if Gc.degree(n) > 0]).copy()
btw = nx.betweenness_centrality(Gc)
top_btw = sorted(btw.items(), key=lambda kv: -kv[1])[:10]
hetero = sum(cat[a] != cat[b] for a, b in co_pairs) / len(co_pairs)

cats_per_job = ejs.assign(c=ejs.skill_id.map(cat)).groupby("job_id").c.nunique().mean()
cats_per_mk = ecs.assign(c=ecs.skill_id.map(cat)).groupby("course_id").c.nunique().mean()

n_edges = {"/".join(k): int(data[k].edge_index.shape[1]) for k in data.edge_types}
ring = {
    "simpul": {"Program_Studi": len(uni), "Mata_Kuliah": len(crs), "Job_Role": len(job), "Skill": len(sk), "total": Gf.number_of_nodes()},
    "busur_per_jenis": n_edges, "total_busur_terarah": int(sum(n_edges.values())),
    "komponen": {"jumlah": len(comps), "terbesar": len(comps[0]), "simpul_terisolasi": len(iso),
                 "Job_Role_terisolasi": len(iso_job), "Skill_terisolasi": iso_sk},
    "mk_tanpa_teaches_skill": int(len(crs) - len(mk_with)), "lowongan_tanpa_skill": int(len(job) - len(job_with)),
    "skill_cakupan": {"di_MK_dan_lowongan": len(s_mk & s_job), "hanya_lowongan": len(s_job - s_mk), "hanya_MK": len(s_mk - s_job),
                      "tidak_keduanya": len(set(sk_ids) - s_mk - s_job)},
    "sparsity": {"MK_x_Skill": round(1 - len(ecs) / (len(crs) * len(sk)), 4), "Job_x_Skill": round(1 - len(ejs) / (len(job) * len(sk)), 4)},
    "rata_skill_per_MK": round(len(ecs) / len(crs), 2), "rata_skill_per_lowongan": round(len(ejs) / len(job), 2),
    "requires_wajib_vs_tambahan": [int((ejs.is_mandatory == 1).sum()), int((ejs.is_mandatory == 0).sum())],
    "top5_derajat_skill": [[name[s], int(deg_tot[s]), int(deg_mk.get(s, 0)), int(deg_job.get(s, 0))] for s in deg_tot.index[:5]],
    "co_occurs": {"pasangan": len(co_pairs), "kepadatan": round(nx.density(Gc_act), 4), "simpul_aktif": Gc_act.number_of_nodes(),
                  "komponen_terbesar": len(max(nx.connected_components(Gc_act), key=len)),
                  "skill_tanpa_pasangan": int(sum(1 for n in Gc if Gc.degree(n) == 0)),
                  "heterofili_lintas_kategori": round(hetero, 4), "pasangan_lintas_kategori": int(sum(cat[a] != cat[b] for a, b in co_pairs))},
    "top10_betweenness": [[name[s], round(v, 4), int(Gc.degree(s))] for s, v in top_btw],
    "rata_kategori_per_lowongan": round(cats_per_job, 2), "rata_kategori_per_MK_berbusur": round(cats_per_mk, 2),
    "klaster_peran": job.role_cluster.value_counts().to_dict(), "jenjang": job.seniority_level.value_counts().to_dict(),
    "kategori_skill": sk.skill_category.value_counts().to_dict(), "jenis_skill": sk.skill_kind.value_counts().to_dict(),
    "teaches_per_sumber": ecs.match_source.value_counts().to_dict(),
}
json.dump(ring, open(OUT / "ena_ringkasan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(ring, ensure_ascii=False, indent=1))

# ---------- Gambar ENA ----------
CAT_COL = {"Programming": "#2b6cb0", "Stats/Math": "#38a169", "ML/AI": "#805ad5", "Data Eng": "#dd6b20", "BI/Viz": "#d69e2e", "MLOps/Cloud": "#e53e3e"}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 7.5), gridspec_kw={"width_ratios": [1.15, 1]})
pos = nx.spring_layout(Gc_act, seed=7, k=0.35)
dg = dict(Gc_act.degree())
nx.draw_networkx_edges(Gc_act, pos, ax=a1, alpha=0.12, width=0.6, edge_color="#718096")
nx.draw_networkx_nodes(Gc_act, pos, ax=a1, node_size=[30 + 6 * dg[n] for n in Gc_act], node_color=[CAT_COL[cat[n]] for n in Gc_act],
                       edgecolors="#1a202c", linewidths=0.5)
OFFS = [(-150, 90), (150, 90), (-170, -80), (160, -90), (0, 130)]  # sebar label agar tidak bertumpuk
for (s, _), off in zip(top_btw[:5], OFFS):
    a1.annotate(name[s], pos[s], xytext=off, textcoords="offset points", fontsize=9, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#4a5568"), arrowprops=dict(arrowstyle="-", color="#4a5568"))
for c, col in CAT_COL.items(): a1.scatter([], [], c=col, s=60, label=c)
a1.legend(title="Kategori skill", loc="lower left", fontsize=8, ncol=2, frameon=True)
a1.set_title(f"A. Jaringan co_occurs_with antar-Skill ({fmt(len(co_pairs))} pasangan, heterofili lintas kategori {dec(hetero * 100, 1)}%)", fontsize=11)
a1.axis("off")
nm = [name[s] for s, _ in top_btw][::-1]; val = [v for _, v in top_btw][::-1]
a2.barh(nm, val, color=[CAT_COL[cat[s]] for s, _ in top_btw][::-1], edgecolor="#1a202c")
for i, (s, v) in enumerate(top_btw[::-1]): a2.text(v + max(val) * 0.01, i, f"{dec(v)} (derajat {Gc.degree(s)})", va="center", fontsize=8)
a2.set_xlim(0, max(val) * 1.3); a2.set_xlabel("Betweenness centrality (jaringan co_occurs_with)")
a2.set_title("B. 10 simpul Skill jembatan (betweenness tertinggi)", fontsize=11)
for s in ["top", "right"]: a2.spines[s].set_visible(False)
fig.suptitle(f"Exploratory Network Analysis (ENA) EduBridge-KG ({fmt(len(job))} lowongan)", fontsize=13, fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "ena_network_centrality.png", dpi=150); plt.close(fig)


# ---------- Gambar ontologi ----------
def box(ax, xy, w, h, title, lines, ec, fc):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.03", ec=ec, fc=fc, lw=2))
    cx = xy[0] + w / 2
    ax.text(cx, xy[1] + h * 0.72, title, ha="center", va="center", fontsize=13, fontweight="bold")
    for i, l in enumerate(lines): ax.text(cx, xy[1] + h * (0.42 - 0.2 * i), l, ha="center", va="center", fontsize=10, color="#2d3748")


def arrow(ax, p, q, text, color="#2d3748", ls="-", rad=0.0, tx=None, bold=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, lw=2, color=color, linestyle=ls, connectionstyle=f"arc3,rad={rad}"))
    if text:
        x, y = tx if tx else ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ax.text(x, y, text, ha="center", va="center", fontsize=10, color=color, fontweight="bold" if bold else "normal")


e = n_edges
fig, ax = plt.subplots(figsize=(13, 8)); ax.set_xlim(0, 13); ax.set_ylim(0, 8); ax.axis("off")
box(ax, (0.6, 5.2), 3.8, 2.0, "Program_Studi", [f"{len(uni)} simpul", "embedding ID terlatih (64-d)"], "#2b6cb0", "#ebf8ff")
box(ax, (8.6, 5.2), 3.8, 2.0, "Job_Role", [f"{fmt(len(job))} simpul", "393 fitur (embedding + klaster\n+ jenjang)"], "#dd6b20", "#fffaf0")
box(ax, (0.6, 1.6), 3.8, 2.0, "Mata_Kuliah", [f"{len(crs)} simpul", "388 fitur (embedding + metadata)"], "#2f855a", "#f0fff4")
box(ax, (8.6, 1.6), 3.8, 2.0, "Skill", [f"{len(sk)} simpul", "390 fitur (embedding + kategori)"], "#6b46c1", "#faf5ff")
arrow(ax, (2.5, 5.15), (2.5, 3.65), f"memiliki_mk\n({fmt(e['program_studi/memiliki_mk/mata_kuliah'])} busur)", tx=(3.55, 4.4))
arrow(ax, (10.5, 5.15), (10.5, 3.65), f"requires_skill\n({fmt(e['job_role/requires_skill/skill'])} busur)", tx=(11.55, 4.4))
arrow(ax, (4.45, 2.9), (8.55, 2.9), f"teaches_skill ({fmt(e['mata_kuliah/teaches_skill/skill'])} busur)", tx=(6.5, 3.2), bold=True)
arrow(ax, (4.45, 2.3), (8.55, 2.3), "", color="#c53030", ls="--")
ax.text(6.5, 1.95, "sasaran prediksi busur\nTugas 1: MK → Skill", ha="center", va="center", fontsize=9.5, color="#c53030", fontweight="bold")
arrow(ax, (9.6, 5.15), (9.6, 3.65), "", color="#c05621", ls="--")
ax.text(6.5, 4.75, "sasaran prediksi busur\nTugas 2: Job → Skill (requires_skill)\nTugas 3: Job → Skill → MK\n(lowongan baru, lewat teaches_skill)", ha="center", va="center", fontsize=9.5, color="#c05621", fontweight="bold")
arrow(ax, (1.6, 1.55), (3.4, 1.55), "", color="#2f855a", rad=0.6)
ax.text(2.5, 0.55, f"prerequisite_of ({e['mata_kuliah/prerequisite_of/mata_kuliah']} busur, parsial)", ha="center", fontsize=9.5)
arrow(ax, (9.6, 1.55), (11.4, 1.55), "", color="#6b46c1", rad=0.6)
ax.text(10.5, 0.55, f"co_occurs_with (PMI > 0, ≥ 5 lowongan: {fmt(len(co_pairs))} pasangan)", ha="center", fontsize=9.5)
ax.text(6.5, 7.6, "Ontologi EduBridge-KG (graf pengetahuan heterogen)", ha="center", fontsize=15, fontweight="bold")
ax.text(6.5, 0.1, f"Total {fmt(Gf.number_of_nodes())} simpul (4 jenis) | 5 jenis busur utama + 4 busur balik = 9 jenis busur, {fmt(ring['total_busur_terarah'])} busur terarah",
        ha="center", fontsize=9.5, color="#4a5568")
fig.savefig(FIG / "ontologi_edubridge_kg.png", dpi=150, bbox_inches="tight"); plt.close(fig)

# ---------- Diagram alur penelitian ----------
steps = [
    ("1. Akuisisi data", "kurikulum 12 prodi (web, PDF)\nlowongan Indeed & JobStreet\n(1 dan 13 Des 2026)", "#ebf8ff", "#2b6cb0"),
    ("2. Wrangling", "buang MK umum/placeholder\nsaring & dedup lowongan\nklaster peran, jenjang", "#ebf8ff", "#2b6cb0"),
    ("3. Ekstraksi skill", "kamus 115 skill + alias\nregex → teaches_skill,\nrequires_skill; PMI → co_occurs", "#ebf8ff", "#2b6cb0"),
    ("4. Bangun graf", "HeteroData PyG: 4 jenis simpul,\n9 jenis busur; fitur simpul\nsentence embedding 384-d", "#ebf8ff", "#2b6cb0"),
    ("5. ENA & EDA", "konektivitas, sentralitas,\nheterofili, sparsity", "#f0fff4", "#2f855a"),
    ("6. Validasi label", "gold set 150 pasangan,\n4 penilai: κ, PABAK, AC1,\npresisi + CI Wilson", "#f0fff4", "#2f855a"),
    ("7. Pemodelan", "HGT, R-GCN, GraphSAGE,\nMLP, XGBoost; tuning HGT\npada data validasi", "#fffaf0", "#dd6b20"),
    ("8. Evaluasi 3 tugas", "MK→Skill, Job→Skill,\nJob→Skill→MK (cold-start);\nCV terkelompok + Wilcoxon", "#fffaf0", "#dd6b20"),
    ("9. Interpretasi & penerapan", "oklusi busur, skill-gap,\nkesiapan prodi × peran,\ncounterfactual", "#faf5ff", "#6b46c1"),
]
fig, ax = plt.subplots(figsize=(15, 7.6)); ax.set_xlim(0, 15); ax.set_ylim(-1.4, 6.2); ax.axis("off")
W, H = 3.0, 1.9
# baris atas kiri→kanan (langkah 1–4), baris bawah kanan→kiri (langkah 5–8), langkah 9 di bawahnya
coords = [(0.3 + i * 3.7, 3.8) for i in range(4)] + [(11.4, 0.9), (7.7, 0.9), (4.0, 0.9), (0.3, 0.9)]
steps_plot = steps[:4] + steps[4:8]
for (x, y), (t, d, fc, ec) in zip(coords, steps_plot):
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=2))
    ax.text(x + W / 2, y + H - 0.35, t, ha="center", va="center", fontsize=11, fontweight="bold")
    ax.text(x + W / 2, y + 0.75, d, ha="center", va="center", fontsize=8.8, color="#2d3748")
for i in range(3):
    x, y = coords[i]; ax.add_patch(FancyArrowPatch((x + W + 0.05, y + H / 2), (coords[i + 1][0] - 0.05, y + H / 2), arrowstyle="-|>", mutation_scale=16, lw=2, color="#2d3748"))
x, y = coords[3]; ax.add_patch(FancyArrowPatch((x + W / 2, y - 0.05), (x + W / 2, 0.9 + H + 0.05), arrowstyle="-|>", mutation_scale=16, lw=2, color="#2d3748"))
for i in range(4, 7):
    x, y = coords[i]; ax.add_patch(FancyArrowPatch((x - 0.05, y + H / 2), (coords[i + 1][0] + W + 0.05, y + H / 2), arrowstyle="-|>", mutation_scale=16, lw=2, color="#2d3748"))
t, d, fc, ec = steps[8]
ax.add_patch(FancyBboxPatch((4.0, -1.2), 6.7, 1.3, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=2))
ax.text(7.35, -0.3, t, ha="center", va="center", fontsize=11, fontweight="bold")
ax.text(7.35, -0.8, d.replace("\n", " "), ha="center", va="center", fontsize=8.8, color="#2d3748")
ax.add_patch(FancyArrowPatch((0.3 + W / 2, 0.85), (3.95, -0.55), arrowstyle="-|>", mutation_scale=16, lw=2, color="#2d3748", connectionstyle="angle,angleA=-90,angleB=180"))
ax.text(7.5, 6.0, "Alur penelitian EduBridge-KG", ha="center", fontsize=14, fontweight="bold")
fig.savefig(FIG / "alur_penelitian.png", dpi=150, bbox_inches="tight"); plt.close(fig)
print("Gambar tersimpan di", FIG)
