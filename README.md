# EduBridge-KG

Penyelarasan semantik-struktural kurikulum S1 Sains Data dan pasar kerja Data/AI Indonesia dengan **Heterogeneous Knowledge Graph**.
Proyek UAS **Graf Sains Data** (S1 Sains Data, FMIPA UNESA), Gasal 2026/2027.

**Dua repositori yang tersambung:**

| Repositori | Isi |
|---|---|
| [`uas-gsd-edubridge-kg`](https://github.com/nazaa-arch/uas-gsd-edubridge-kg) (repo ini) | kode: notebook, skrip pipeline, model, laporan |
| [`edubridge-kg-dataset`](https://github.com/nazaa-arch/edubridge-kg-dataset) | **dataset mandiri**: data mentah, 7 CSV bersih, `hetero_graph.pt`, kartu dataset |

Dataset dipasang di repo ini sebagai *git submodule* pada folder `data/`, sehingga path `data/processed/...` di semua kode tetap berlaku.

> **Status (13 Des 2026):** tahap data selesai dan diperbarui (474 lowongan, pengambilan kedua 13 Des termasuk lowongan magang). Pemodelan, ablasi, LOCO, interpretasi, skill-gap, counterfactual, dan validasi gold set ada di `notebooks/notebook_newfixed.ipynb` (notebook 04). Jawaban atas lima komentar dosen (gold set, embedding vs keyword, justifikasi HGT, deskripsi skill, formulasi Job→Skill→MK) ada di `notebooks/05_jawaban_dosen.ipynb` dan dirangkum di **`docs/JAWABAN_KOMENTAR_DOSEN.md`**. Sisa pekerjaan: menulis laporan akhir.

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

Tugas: (1) *heterogeneous link prediction* `teaches_skill` (MK→Skill); (2) `requires_skill` (Job→Skill); (3) alur **Job→Skill→MK** untuk lowongan baru; lalu peta skill-gap dan matriks kesiapan prodi × peran.

## Data saat ini

| | Jumlah |
|---|---|
| Program studi (kampus) | 12 |
| Mata kuliah (setelah filter MK umum/placeholder) | 533 |
| Lowongan Data/AI Indonesia (unik, relevan; 1 dan 13 Des 2026) | 474 (26 magang) |
| Skill (kamus) | 115 |
| Busur `teaches_skill` / `requires_skill` | 632 / 4.876 |
| Busur `prerequisite_of` | 36 (parsial) |
| Pasangan `co_occurs_with` (PMI > 0, ≥ 5 lowongan) | 1.360 |
| Tipe relasi di `HeteroData` | 9 (5 relasi + 4 `rev_*`) |

Kampus: UNESA, ITS, UNAIR, IPB, UPN Jatim, ITERA, UNS, UT, UIN Salatiga, Brawijaya, Telkom Surabaya, Telkom Bandung.

## Hasil (data 13 Des 2026)

Ringkasan lengkap dan jawaban per komentar dosen: [`docs/JAWABAN_KOMENTAR_DOSEN.md`](docs/JAWABAN_KOMENTAR_DOSEN.md). Semua angka dijalankan ulang di GPU lokal (RTX 3050) dengan data terbaru.

**Tugas 1 — MK→Skill** (CV 5-fold terkelompok per nama MK × 5 seed = 25 run per model)

| Model | PR-AUC (utama) | ROC-AUC | Hits@10 | MRR |
|---|---|---|---|---|
| HGT bawaan (2 lapisan, tanpa residual) | 0,884 ± 0,031 | 0,879 | 0,636 | 0,360 |
| **HGT-tuned** (dipilih dari skor validasi: 2 lapisan, 128-d, residual) | 0,934 ± 0,019 | 0,931 | 0,792 | 0,536 |
| R-GCN | 0,908 ± 0,044 | 0,909 | 0,708 | 0,433 |
| GraphSAGE | 0,922 ± 0,019 | 0,922 | 0,757 | 0,475 |
| MLP (tanpa graf) | 0,939 ± 0,021 | 0,936 | 0,797 | 0,542 |
| XGBoost | **0,967 ± 0,010** | 0,960 | 0,885 | 0,718 |

**Tugas 2 — Job→Skill** (lowongan hanya diketahui judulnya; 5 fold × 3 seed): **HGT-tuned 0,912** > XGBoost 0,906 > GraphSAGE 0,905 > R-GCN 0,904 > MLP 0,903 ≫ popularitas 0,811. HGT-tuned unggul signifikan atas MLP (Wilcoxon p = 0,004), R-GCN, dan GraphSAGE (p < 0,05); atas XGBoost p = 0,055.

**Tugas 3 — Job→Skill→MK untuk lowongan baru** (MK NDCG@10): XGBoost 0,704, MLP 0,673, HGT-tuned 0,670, popularitas 0,625.

Temuan pendukung:
- **Koneksi residual** adalah kunci HGT: rata-rata PR-AUC 0,917 dengan residual vs 0,835 tanpa residual (grid 32 konfigurasi).
- **Ablasi fitur Skill** (HGT-tuned): embedding nama 0,934 > ID 0,917 > kategori/keyword 0,906. Uji 366 alias: keyword tidak menemukan apa pun untuk 71,6% alias; embedding Hits@5 0,484.
- **Gold set** (4 penilai, 150 pasangan): presisi label nama MK 0,980 [0,929–0,994], silabus 0,806 [0,637–0,908]; κ penilai 1–2 = 0,679, PABAK 0,801, Gwet AC1 0,856. Membuang label yang ditolak penilai mengubah PR-AUC ≤ 0,001.
- **Uji sirkularitas:** pada 112 busur yang skill-nya hanya ada di silabus, aturan kamus nama MK tidak menemukan satu pun, sedangkan model mencapai ROC-AUC 0,84–0,88.
- **Kesenjangan makna skill kampus vs lapangan** (kosinus rata-rata 0,773); terjauh: NLP 0,459, Pengujian Hipotesis 0,537, Computer Vision 0,615.
- **Kesiapan prodi × peran:** Data Engineer dan ML Engineer paling kurang disiapkan; skill yang paling diminta tetapi jarang tertulis di kurikulum: Microsoft Excel, Dashboard, SQL, Power BI.
- **Leave-one-campus-out** (PR-AUC): UNESA 0,884 (HGT) / 0,973 (XGBoost); UPN 0,814 / 0,963; Telkom Bandung ≥ 0,96 karena 36 nama MK sama dengan Telkom Surabaya (alasan dipakainya CV terkelompok).
- **Counterfactual** (UNESA, UNAIR, ITS; suntik MLOps, Generative AI/LLM, Airflow): perubahan skor kecocokan total −0,74% s.d. +2,00%. Diperlakukan sebagai respons model, bukan klaim kausal.

**Kesimpulan:** HGT tidak selalu unggul. Bila fitur teks sudah memuat jawabannya (label MK→Skill dibentuk dari nama MK), XGBoost terkuat. Bila informasi ada di struktur graf (Job→Skill), HGT-tuned terbaik. Nilai utama graf ada pada penalaran lintas jalur Job→Skill→MK dan peta kesiapan prodi.

Gambar keluaran ada di `outputs/figures/`, tabel angka di `outputs/*.csv`.

### Keterbatasan yang perlu dibaca

- Label `teaches_skill` diekstrak dari **nama MK** (dan silabus bila ada; hanya ±76 MK punya silabus/RPS asli). Rata-rata ±1,2 skill per MK. Gold set awal menunjukkan label silabus dengan aturan lama hanya tepat 55%; setelah aturan diperketat (674 → 632 busur) presisinya 0,806. Label `requires_skill` belum divalidasi gold set.
- 80 dari 533 MK tidak punya skill terdeteksi; sebagian memang bukan hard skill.
- Telkom Bandung dan Telkom Surabaya hampir identik (37 dari 39 nama MK sama). Split data uji sebaiknya per kampus atau digrup agar tidak bocor.
- Jumlah lowongan relevan (474) masih di bawah target awal 500–800. Indeed dan JobStreet menjadi sumber efektif; LinkedIn/Glassdoor tidak menghasilkan deskripsi. Dua pengambilan berjarak 12 hari belum cukup untuk analisis tren.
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
│   ├── notebook_newfixed.ipynb # 04: GNN modeling, ablasi, LOCO, explain, skill-gap, counterfactual, gold set
│   └── 05_jawaban_dosen.ipynb  # 05: jawaban 5 komentar dosen, HGT-tuned, Job→Skill→MK, kesiapan prodi
├── scripts/                 # kode yang dipanggil notebook
├── docs/                    # buku panduan, laporan kemajuan, JAWABAN_KOMENTAR_DOSEN.md
└── outputs/                 # tabel hasil (CSV/JSON) dan figures/ (gambar notebook 04 dan 05)
```

Tujuh CSV di `data/processed/`: `nodes_university`, `nodes_course`, `nodes_job`, `nodes_skill`, `edges_course_skill`, `edges_job_skill`, `edges_course_prereq`.
Relasi `memiliki_mk` diturunkan dari `univ_id` di `nodes_course.csv`; `co_occurs_with` dihitung dari `edges_job_skill.csv` lewat PMI.

## Cara menjalankan

Pipeline data (notebook 03 atau skrip `scripts/`) berjalan di CPU. Notebook 04 dan 05 butuh GPU: di GPU lokal RTX 3050 6 GB masing-masing ±57 dan ±72 menit; di Kaggle 2× T4 notebook 04 lebih cepat karena dijalankan paralel. Notebook 05 membaca keluaran notebook 04 (`outputs/oof_edge_scores.csv`, `outputs/benchmark_runs.csv`), jadi jalankan 04 dulu. Jalankan dari folder repo, atau set `EDK_DATA` dan `EDK_OUT` ke path absolut folder `data/` dan `outputs/`.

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
