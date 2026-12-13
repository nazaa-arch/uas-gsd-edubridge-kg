# EduBridge-KG

Penyelarasan semantik-struktural kurikulum S1 Sains Data dan pasar kerja Data/AI Indonesia dengan **Heterogeneous Knowledge Graph**.
Proyek UAS **Graf Sains Data** (S1 Sains Data, FMIPA UNESA), Gasal 2026/2027.

**Dua repositori yang tersambung:**

| Repositori | Isi |
|---|---|
| [`uas-gsd-edubridge-kg`](https://github.com/nazaa-arch/uas-gsd-edubridge-kg) (repo ini) | kode: notebook, skrip pipeline, model, laporan |
| [`edubridge-kg-dataset`](https://github.com/nazaa-arch/edubridge-kg-dataset) | **dataset mandiri**: data mentah, 7 CSV bersih, `hetero_graph.pt`, kartu dataset |

Dataset dipasang di repo ini sebagai *git submodule* pada folder `data/`, sehingga path `data/processed/...` di semua kode tetap berlaku.

> **Status (13 Des 2026, laporan kemajuan):** tahap data selesai; pemodelan (HGT, R-GCN, GraphSAGE, MLP, XGBoost), uji konfigurasi HGT, ablasi fitur Skill, uji leave-one-campus-out, interpretasi (edge occlusion), peta skill-gap, simulasi counterfactual, dan validasi gold set sudah berjalan di `notebooks/notebook_newfixed.ipynb`. Sisa pekerjaan: menetapkan konfigurasi HGT final (L=1 atau regularisasi) dan menulis laporan akhir. Laporan kemajuan ada di `docs/Laporan_Kemajuan_EduBridge-KG.pdf`.

## Tim

| Anggota | Peran |
|---|---|
| Sandi Ardi Prayitno | Akuisisi data, scraping, `DATA_CARD.md` |
| Muhammad Naza Firmansyah | Wrangling, kamus skill, ekstraksi, embedding, `HeteroData` |
| Arif Raharjo | Pemodelan GNN, baseline, evaluasi, kontrafaktual |
| Mohammad Tyas Subianto | Visualisasi, dokumentasi, GitHub |

## Ide singkat

Skill adalah jembatan antara kampus dan industri.

```
Program_Studi -[memiliki_mk]-> Mata_Kuliah -[teaches_skill]-> Skill <-[requires_skill]- Job_Role
                               Mata_Kuliah -[prerequisite_of]-> Mata_Kuliah        Skill <-[co_occurs_with]-> Skill
```

Tugas utama: *heterogeneous link prediction* pada `teaches_skill` (skill industri yang belum tercakup MK), lalu analisis skill-gap per prodi.

## Data saat ini

| | Jumlah |
|---|---|
| Program studi (kampus) | 12 |
| Mata kuliah (setelah filter MK umum/placeholder) | 533 |
| Lowongan Data/AI Indonesia (unik, relevan) | 294 |
| Skill (kamus) | 115 |
| Busur `teaches_skill` / `requires_skill` | 632 / 3.101 |
| Busur `prerequisite_of` | 36 (parsial) |
| Pasangan `co_occurs_with` (PMI > 0, ≥ 5 lowongan) | 1.035 |
| Tipe relasi di `HeteroData` | 9 (5 relasi + 4 `rev_*`) |

Kampus: UNESA, ITS, UNAIR, IPB, UPN Jatim, ITERA, UNS, UT, UIN Salatiga, Brawijaya, Telkom Surabaya, Telkom Bandung.

## Hasil sementara (laporan kemajuan)

Grouped 5-fold CV per nama MK ternormalisasi (310 grup) × 5 seed = 25 run per model, 2× Tesla T4.

| Model | PR-AUC (utama) | CI 95% PR-AUC | ROC-AUC | Hits@10 | MRR |
|---|---|---|---|---|---|
| HGT (2 lapisan, 4 head, 128-d) | 0,881 ± 0,034 | [0,868; 0,895] | 0,879 ± 0,033 | 0,651 ± 0,086 | 0,368 ± 0,058 |
| R-GCN (4 basis) | 0,918 ± 0,026 | [0,908; 0,928] | 0,917 ± 0,023 | 0,740 ± 0,071 | 0,447 ± 0,069 |
| GraphSAGE | 0,921 ± 0,023 | [0,912; 0,930] | 0,918 ± 0,021 | 0,744 ± 0,059 | 0,480 ± 0,062 |
| MLP (tanpa graf) | 0,938 ± 0,016 | [0,932; 0,944] | 0,934 ± 0,015 | 0,798 ± 0,058 | 0,534 ± 0,076 |
| XGBoost (fitur pasangan + kosinus) | 0,964 ± 0,009 | [0,960; 0,968] | 0,957 ± 0,012 | 0,884 ± 0,028 | 0,716 ± 0,035 |

- **Konfigurasi HGT** (seed 0): 1 lapisan (`d128_h4_L1_gelu`) PR-AUC 0,912 > 2 lapisan 0,901 > 3 lapisan 0,847 (gejala over-smoothing); GELU > ReLU, 128-d > 64-d.
- **Ablasi fitur Skill** (HGT): teks+kategori 390-d 0,890 > ID 64-d 0,870 > kategori 6-d 0,852.
- **Leave-one-campus-out**: UNESA 0,901 (HGT) / 0,975 (XGBoost); UPN 0,840 / 0,961; Telkom Bandung 0,939–0,998 karena 36 nama MK sama dengan Telkom Surabaya (bocor), alasan dipakainya CV terkelompok.
- **Gold set** (150 pasangan): κ penilai 1–2 = 0,679. Pada 133 busur aktif, presisi mayoritas penilai 1–3: nama MK 0,980 (97/99), silabus 0,806 (25/31). Penilai ke-4 dikeluarkan (κ ≤ 0,054).
- **Mengapa MLP/XGBoost unggul:** 520 dari 632 label berasal dari pencocokan kamus pada nama MK, padahal fitur simpul juga memuat embedding nama; model non-graf bisa mempelajari aturan pencocokan itu langsung. Nilai tambah GNN dibahas lewat deteksi derau label, peta skill-gap, dan counterfactual.
- **Interpretasi:** GNNExplainer PyG belum mendukung `HGTConv`, jadi kontribusi busur ditelusuri dengan edge occlusion.
- **Counterfactual** (UNESA, UNAIR, ITS; suntik MLOps, Generative AI/LLM, Airflow): skor kecocokan total naik +0,52% s.d. +2,79%, efek rambatan ke skill lain −0,13% s.d. −1,20%. Diperlakukan sebagai respons model, bukan klaim kausal.

Gambar keluaran ada di `outputs/figures/` (benchmark, kurva latih, ablasi, LOCO, subgraf penjelas, heatmap skill-gap, counterfactual, validasi gold set, ENA, ontologi).

### Keterbatasan yang perlu dibaca

- Label `teaches_skill` diekstrak dari **nama MK** (dan deskripsi bila ada; hanya ±76 MK punya silabus/RPS asli). Rata-rata ±1,2 skill per MK. Audit gold set awal (1 penilai, 150 pasangan sebelum perbaikan): ketepatan label dari nama MK 93%, dari silabus 53%. Setelah skill luas tidak lagi diambil dari deskripsi (674 → 632 busur), presisi label silabus naik menjadi 0,806 (3 penilai, lihat hasil di atas).
- 80 dari 533 MK tidak punya skill terdeteksi; sebagian memang bukan hard skill.
- Telkom Bandung dan Telkom Surabaya hampir identik (37 dari 39 nama MK sama). Split data uji sebaiknya per kampus atau digrup agar tidak bocor.
- Jumlah lowongan relevan (294) di bawah target awal 500–800. Indeed dan JobStreet menjadi sumber efektif; LinkedIn/Glassdoor tidak menghasilkan deskripsi.
- UNESA dan UNAIR memiliki kekosongan di sumbernya (lihat `data/raw/kurikulum/CATATAN_SUMBER.md`). `curriculum_year` kosong untuk UB, Telkom Surabaya, dan Telkom Bandung.

## Struktur repositori

```
├── README.md
├── data/                    # SUBMODULE → repo edubridge-kg-dataset
│   ├── raw/                 # hasil scraping/unduhan mentah (berkas PDF besar ada di Google Drive)
│   ├── processed/           # 7 CSV bersih + daftar MK yang dikecualikan
│   ├── graph/               # hetero_graph.pt + graph_stats.json (+ varian ablasi Skill)
│   └── gold/                # gold set 150 pasangan, lembar 4 penilai, gold_set_hasil.csv
├── notebooks/
│   ├── 03_wrangling_kg.ipynb   # pipeline cleaning → ekstraksi skill → HeteroData
│   └── notebook_newfixed.ipynb # 04: GNN modeling, ablasi, LOCO, explain, skill-gap, counterfactual, gold set
├── scripts/                 # kode yang dipanggil notebook
├── docs/                    # buku panduan, laporan kemajuan
└── outputs/figures/         # 12 gambar hasil notebook 04
```

Tujuh CSV di `data/processed/`: `nodes_university`, `nodes_course`, `nodes_job`, `nodes_skill`, `edges_course_skill`, `edges_job_skill`, `edges_course_prereq`.
Relasi `memiliki_mk` diturunkan dari `univ_id` di `nodes_course.csv`; `co_occurs_with` dihitung dari `edges_job_skill.csv` lewat PMI.

## Cara menjalankan

Pipeline data (notebook 03) berjalan di CPU. Notebook 04 (`notebook_newfixed.ipynb`) dijalankan di GPU 2× Tesla T4; benchmark 125 run selesai sekitar 4,7 menit.

```bash
git clone --recurse-submodules https://github.com/nazaa-arch/uas-gsd-edubridge-kg.git
cd uas-gsd-edubridge-kg
pip install torch torch_geometric sentence-transformers pandas beautifulsoup4 lxml
# lalu buka notebooks/03_wrangling_kg.ipynb dan jalankan semua sel
```

Kalau sudah terlanjur clone tanpa `--recurse-submodules` (folder `data/` kosong): `git submodule update --init`.
Untuk memperbarui dataset ke versi terbaru: `git submodule update --remote data`, lalu commit penunjuk submodule-nya.

Di Google Colab: sel pertama notebook meng-clone repo beserta submodule-nya, lalu jalankan semua sel.
Catatan: `hetero_graph.pt` dibuat dengan PyG 2.8.1 / torch 2.14 (Colab). Gunakan versi yang sama saat melatih agar berkas dapat dimuat.

## Penggunaan Generative AI

Penggunaan Generative/Agentic AI dilaporkan pada formulir pernyataan yang diunggah bersama laporan akhir, sesuai ketentuan UAS.

## Data besar

Berkas PDF kurikulum mentah dan arsip data lain disimpan di Google Drive tim: **(tautan ditambahkan setelah folder dibuat)**. Detail sumber, proses pembersihan, keterbatasan, dan hak penggunaan dataset ada di README repo [`edubridge-kg-dataset`](https://github.com/nazaa-arch/edubridge-kg-dataset).
