# EduBridge-KG

Penyelarasan semantik-struktural kurikulum S1 Sains Data dan pasar kerja Data/AI Indonesia dengan **Heterogeneous Knowledge Graph**.
Proyek UAS **Graf Sains Data** (S1 Sains Data, FMIPA UNESA), Gasal 2026/2027.

**Dua repositori yang tersambung:**

| Repositori | Isi |
|---|---|
| [`uas-gsd-edubridge-kg`](https://github.com/nazaa-arch/uas-gsd-edubridge-kg) (repo ini) | kode: notebook, skrip pipeline, model, laporan |
| [`edubridge-kg-dataset`](https://github.com/nazaa-arch/edubridge-kg-dataset) | **dataset mandiri**: data mentah, 7 CSV bersih, `hetero_graph.pt`, kartu dataset |

Dataset dipasang di repo ini sebagai *git submodule* pada folder `data/`, sehingga path `data/processed/...` di semua kode tetap berlaku.

> **Status (1 Des 2026):** tahap data selesai (kurikulum, lowongan, 7 CSV, `HeteroData`). Pemodelan GNN, analisis kontrafaktual, dan visualisasi belum dikerjakan. Judul final menunggu persetujuan dosen.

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

### Keterbatasan yang perlu dibaca

- Label `teaches_skill` diekstrak dari **nama MK** (dan deskripsi bila ada; hanya ±76 MK punya silabus/RPS asli). Rata-rata ±1,2 skill per MK. Audit gold set awal (1 penilai, 150 pasangan sebelum perbaikan): ketepatan label dari nama MK 93%, dari silabus 53%. Skill luas (Big Data, Pemrograman, dll.) lalu tidak lagi diambil dari deskripsi; pengukuran ulang oleh 3 penilai menyusul.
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
│   └── graph/               # hetero_graph.pt + graph_stats.json
├── notebooks/
│   └── 03_wrangling_kg.ipynb   # pipeline cleaning → ekstraksi skill → HeteroData
├── scripts/                 # kode yang dipanggil notebook
└── outputs/figures/         # (diisi Anggota 3 & 4)
```

Tujuh CSV di `data/processed/`: `nodes_university`, `nodes_course`, `nodes_job`, `nodes_skill`, `edges_course_skill`, `edges_job_skill`, `edges_course_prereq`.
Relasi `memiliki_mk` diturunkan dari `univ_id` di `nodes_course.csv`; `co_occurs_with` dihitung dari `edges_job_skill.csv` lewat PMI.

## Cara menjalankan

Seluruh pipeline berjalan di CPU (GPU tidak wajib).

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
