# Jawaban atas Komentar Dosen — EduBridge-KG

**Komentar dari:** Ibnu Febry Kurniawan (2 Des 2026)
**Status per:** 13 Des 2026
**Notebook bukti:** `notebooks/05_jawaban_dosen.ipynb` (jawaban komentar) dan `notebooks/notebook_newfixed.ipynb` (benchmark utama, notebook 04). Semua angka di dokumen ini berasal dari keluaran kedua notebook itu (folder `outputs/`).

## Ringkasan

| No | Komentar dosen | Jawaban singkat |
|---|---|---|
| 1 | *Ground truth* dataset masih dipertanyakan | Label sudah divalidasi 4 penilai. Label dari nama MK tepat 98%, label dari silabus tepat 81% setelah aturan diperketat. Hasil benchmark tidak berubah bila label yang ditolak penilai dibuang. |
| 2 | Mengapa embedding teks, bukan keyword (skill sebagai 1 jenis simpul)? | Skill **sudah** satu jenis simpul. Keyword tetap dipakai untuk membentuk busur. Embedding dipakai sebagai fitur karena menangkap sinonim; dibuktikan dengan uji alias dan ablasi. |
| 3 | Justifikasi Transformer kurang jelas; referensi Hu (2020) di mana? | Referensi dicantumkan lengkap. HGT di-*tuning* dengan adil: naik dari 0,884 ke 0,934 dan menjadi model terbaik di tugas Job→Skill, tetapi tetap kalah dari XGBoost di MK→Skill. |
| 4 | Deskripsi simpul skill kurang sesuai di lapangan; siapa yang mendeskripsikan (univ, CPMK, CPL)? | Skill kini dideskripsikan dari dua sisi: lapangan (kalimat lowongan) dan kampus (CPMK/silabus). Kesenjangan makna keduanya diukur per skill. |
| 5 | Formulasi masalah: seharusnya Job → Skill → MK? | Disetujui dan diterapkan: tugas Job→Skill, alur Job→Skill→MK untuk lowongan baru, dan matriks kesiapan prodi × peran. |

## Perubahan data sejak laporan kemajuan

| | Laporan kemajuan (1 Des) | Sekarang (13 Des) |
|---|---|---|
| Lowongan relevan | 294 | **474** (259 dari 1 Des, 215 dari 13 Des) |
| Lowongan magang | 0 | 26 |
| Busur `requires_skill` | 3.101 | 4.876 |
| Pasangan `co_occurs_with` | 1.035 | 1.360 |
| Baris lowongan mentah | 1.870 | 4.043 |

Pengambilan kedua menambah kata kunci magang/*internship* dan peran turunan (Analytics Engineer, Data Architect, MLOps, NLP Engineer, Power BI). Lowongan yang sama yang diunggah ulang dihitung sekali. Prodi (12), MK (533), skill (115), dan `teaches_skill` (632) tidak berubah.

---

## Komentar 1 — *Ground truth* dataset

### Masalahnya
Busur `teaches_skill` (MK mengajarkan skill) dibuat otomatis dengan kamus skill (regex) pada nama dan silabus MK, bukan oleh pakar. Ada dua pertanyaan: (a) seberapa tepat labelnya, dan (b) apakah model hanya menghafal aturan kamus.

### (a) Ketepatan label — gold set 4 penilai
150 pasangan MK–Skill dinilai manual oleh 4 anggota tim dengan panduan yang sama (`data/gold/PANDUAN_PENILAI.md`).

**Presisi label (penilaian akhir, selang kepercayaan Wilson 95%):**

| Sumber label | Cakupan | Dinilai | Benar | Presisi | CI 95% |
|---|---|---|---|---|---|
| Nama MK | busur di graf final | 99 | 97 | **0,980** | [0,929 – 0,994] |
| Silabus | 150 sampel awal (aturan lama) | 47 | 26 | 0,553 | [0,412 – 0,686] |
| Silabus | busur di graf final (aturan diperketat) | 31 | 25 | **0,806** | [0,637 – 0,908] |

Gold set membuktikan aturan lama (cukup 1 sebutan di silabus) terlalu longgar. Aturan diperketat menjadi minimal 2 sebutan (bobot 0,6) atau 4 sebutan (bobot 0,8), dan presisi naik dari 0,553 ke 0,806.

**Kesepakatan antarpenilai:**

| Pasangan | n | Kesepakatan | Cohen κ | PABAK | Gwet AC1 |
|---|---|---|---|---|---|
| Penilai 1 – 2 | 141 | 90,1% | **0,679** | 0,801 | 0,856 |
| Penilai 1 – 3 | 147 | 81,6% | 0,173 | 0,633 | 0,768 |
| Penilai 2 – 3 | 141 | 83,0% | 0,241 | 0,660 | 0,784 |
| Penilai 3 – 4 | 147 | 79,6% | 0,054 | 0,592 | 0,743 |
| Fleiss κ (penilai 1–3) | | | 0,398 | | |

Mengapa κ sebagian pasangan rendah padahal kesepakatannya 80%? Karena 80–88% jawaban adalah "Ya". Pada kondisi ini κ turun drastis walau penilai jarang berbeda pendapat (paradoks κ; Feinstein & Cicchetti, 1990). Karena itu kami juga melaporkan PABAK dan Gwet AC1, yang tidak terpengaruh ketimpangan proporsi. Penilai 4 paling sering berbeda dari penilai 1 dan 2 (kesepakatan ±69%). Karena itu label akhir di `data/gold/gold_set_hasil.csv` memakai suara mayoritas keempat penilai (kolom `mayoritas`).

### (b) Apakah model hanya meniru kamus?
Skor *out-of-fold* (CV terkelompok per nama MK) dipisah menurut sumber label:

| Sumber label | Busur | Aturan kamus (nama MK) | HGT | GraphSAGE | MLP | XGBoost |
|---|---|---|---|---|---|---|
| Nama MK | 520 | menemukan semua | 0,886 | 0,931 | 0,946 | 0,974 |
| Silabus saja | 112 | **tidak menemukan satu pun** | 0,843 | 0,874 | 0,880 | 0,871 |

(angka = ROC-AUC)

Pada busur yang skill-nya hanya tertulis di silabus, aturan kamus nama MK tidak bisa menemukan satu pun, tetapi model tetap mencapai ROC-AUC 0,84–0,88. Artinya model belajar dari hal lain di luar aturan pembentuk label, yaitu kemiripan makna nama MK dan struktur graf. Namun, pada busur dari nama MK, skor XGBoost yang sangat tinggi (0,974) sebagian memang karena tugasnya mudah: jawabannya ada di nama MK.

### (c) Apakah label yang salah merusak hasil?
- Membuang label yang ditolak penilai mengubah PR-AUC semua model paling banyak **0,001**.
- Skor model bisa dipakai untuk mendeteksi label yang salah. Pada label yang ditolak penilai, skor XGBoost rata-rata 0,386, sedangkan pada label yang diterima 0,754 (AUC 0,786).

### Kesimpulan komentar 1
*Ground truth* kami adalah **silver standard** (dibentuk otomatis) yang **sudah divalidasi** manusia. Label dari nama MK sangat tepat (98%), label dari silabus cukup tepat (81%) setelah aturan diperketat, dan hasil benchmark tidak sensitif terhadap label yang salah. Keterbatasan yang tetap kami akui:
- Gold set untuk label silabus masih kecil (31 busur).
- Label `requires_skill` (lowongan) belum divalidasi formal.
- Label hanya mencakup skill yang tertulis eksplisit. Skill tersirat (misalnya Excel yang dipakai di MK statistika tanpa disebut) tidak tercatat.

---

## Komentar 2 — Embedding teks vs keyword untuk skill

### Klarifikasi desain
Skill **sudah** menjadi satu jenis simpul (`Skill`, 115 simpul), sesuai saran dosen. Keyword dan embedding dipakai untuk dua hal berbeda:

| | Keyword (kamus alias) | Embedding teks |
|---|---|---|
| Dipakai untuk | **membentuk busur** `teaches_skill` dan `requires_skill` | **fitur simpul** (vektor masukan model) |
| Kelebihan | presisi tinggi, mudah diaudit | menangkap sinonim dan istilah yang tidak ada di kamus |
| Kelemahan | setiap alias harus ditulis manual | bisa keliru untuk istilah yang sangat spesifik |

Jadi pertanyaannya bukan "keyword atau embedding", melainkan "fitur simpul skill apa yang paling berguna bagi model". Itu yang kami uji.

### Uji 2a — Resolusi alias (366 alias dari kamus)
Setiap alias di kamus (misalnya `pembelajaran mesin`, `mysql`, `typescript`) dicari skill bakunya tanpa melihat kamus:

| Metode | Hits@1 | Hits@5 | MRR | Alias tanpa kecocokan sama sekali |
|---|---|---|---|---|
| Keyword (kesamaan kata) | 0,235 | 0,243 | 0,249 | **71,6%** |
| Embedding (kosinus) | **0,344** | **0,484** | **0,416** | 0% |

Keyword gagal total untuk 7 dari 10 alias karena tidak ada kata yang sama (misalnya `mysql` → *SQL*, `typescript` → *JavaScript*). Embedding menemukan skill yang benar di 5 teratas untuk hampir separuh alias. Embedding juga belum sempurna (misalnya `pandas` belum terhubung ke *Python*), sehingga **kamus alias manual tetap dipakai untuk membentuk busur**, dan embedding hanya sebagai fitur.

### Uji 2b — Ablasi fitur simpul Skill (link prediction MK→Skill, 5 fold × 3 seed)

| Fitur simpul Skill | HGT-tuned PR-AUC | MLP PR-AUC |
|---|---|---|
| Kategori saja (6-d) = **skill sebagai keyword/label** | 0,906 ± 0,025 | 0,799 ± 0,040 |
| ID yang dilatih (tanpa teks) | 0,917 ± 0,024 | 0,918 ± 0,022 |
| **Embedding nama + kategori (dipakai)** | **0,934 ± 0,018** | 0,930 ± 0,025 |
| Embedding nama + deskripsi industri + kategori | 0,932 ± 0,018 | 0,931 ± 0,018 |

### Kesimpulan komentar 2
Embedding teks memberi kenaikan nyata dibanding memperlakukan skill sebagai keyword: +2,8 poin untuk HGT dan +13 poin untuk MLP. Embedding juga menangkap alias yang terlewat oleh keyword. Keyword tetap dipertahankan sebagai pembentuk busur karena presisinya tinggi (komentar 1).

---

## Komentar 3 — Justifikasi Transformer dan referensi Hu (2020)

### Referensi
Hu, Z., Dong, Y., Wang, K., & Sun, Y. (2020). *Heterogeneous Graph Transformer.* Proceedings of The Web Conference 2020, 2704–2710. https://doi.org/10.1145/3366423.3380027

Referensi ini sudah tercantum sebagai nomor 6 di daftar pustaka laporan kemajuan, dan kini juga dibahas di notebook 05 §3. Di laporan akhir, referensi ini perlu dirujuk langsung di bagian metode saat HGT dijelaskan, tidak hanya muncul di daftar pustaka.

### Alasan teoretis memilih HGT
1. **Graf heterogen:** 4 jenis simpul dan 9 jenis relasi. HGT memberi proyeksi *query/key/value* terpisah per jenis simpul dan bobot per jenis relasi. GraphSAGE memperlakukan semua simpul sama, sedangkan R-GCN hanya membedakan relasi.
2. **Atensi bergantung konteks:** satu skill (misalnya Python) dibutuhkan ratusan lowongan dari peran yang berbeda. Atensi memberi bobot tetangga yang berbeda per pasangan, bukan rata-rata.
3. **Heterofili tinggi:** 69,6% tetangga lintas kategori (analisis ENA di laporan kemajuan). Agregasi rata-rata cenderung mencampur sinyal yang tidak sejenis.
4. **Prior relasi μ yang dipelajari** memberi interpretasi relasi mana yang paling berpengaruh.

### Teori diuji: tuning yang adil
Di laporan kemajuan, HGT bawaan justru paling rendah. Agar perbandingan adil, HGT di-*tuning* pada **skor validasi** (bukan skor uji) dengan 32 konfigurasi: 1–2 lapisan, dimensi 64/128, dropout 0,2/0,5, dengan/tanpa koneksi residual, *learning rate* 1e-3/5e-3.

- **Temuan kunci: koneksi residual.** Rata-rata PR-AUC konfigurasi dengan residual 0,917, tanpa residual 0,835 (+8,2 poin). Tanpa residual, representasi simpul menjadi terlalu mirip setelah beberapa lapisan (*over-smoothing*).
- **Konfigurasi terpilih:** 2 lapisan, dimensi 128, dropout 0,2, residual, *learning rate* 1e-3.

### Hasil pada tiga tugas (PR-AUC, rata-rata ± SD)

**Tugas 1 — MK→Skill (5 fold × 5 seed)**

| Model | PR-AUC | ROC-AUC | Hits@10 | MRR |
|---|---|---|---|---|
| HGT (bawaan, laporan kemajuan) | 0,884 ± 0,031 | 0,879 | 0,636 | 0,360 |
| **HGT-tuned** | **0,934 ± 0,019** | 0,931 | 0,792 | 0,536 |
| R-GCN | 0,908 ± 0,044 | 0,909 | 0,708 | 0,433 |
| GraphSAGE | 0,922 ± 0,019 | 0,922 | 0,757 | 0,475 |
| MLP | 0,939 ± 0,021 | 0,936 | 0,797 | 0,542 |
| XGBoost | **0,967 ± 0,010** | 0,960 | 0,885 | 0,718 |

**Tugas 2 — Job→Skill (5 fold × 3 seed; lowongan hanya diketahui judulnya)**

| Model | PR-AUC | Hits@10 | MRR |
|---|---|---|---|
| **HGT-tuned** | **0,912 ± 0,008** | 0,725 | 0,423 |
| XGBoost | 0,906 ± 0,005 | 0,721 | 0,417 |
| GraphSAGE | 0,905 ± 0,010 | 0,702 | 0,402 |
| R-GCN | 0,904 ± 0,011 | 0,697 | 0,394 |
| MLP | 0,903 ± 0,009 | 0,698 | 0,397 |
| Popularitas skill | 0,811 ± 0,010 | 0,494 | 0,227 |
| Ko-okurensi skill | 0,741 ± 0,011 | 0,581 | 0,287 |

**Uji signifikansi (Wilcoxon berpasangan, seed dan fold yang sama):**

| Tugas | HGT-tuned vs | Selisih | HGT-tuned menang | p |
|---|---|---|---|---|
| MK→Skill | HGT bawaan | +0,050 | 96% | < 0,001 |
| MK→Skill | GraphSAGE | +0,012 | 68% | 0,016 |
| MK→Skill | MLP | −0,005 | 44% | 0,220 (tidak berbeda) |
| MK→Skill | XGBoost | −0,033 | 0% | < 0,001 |
| Job→Skill | MLP | +0,009 | 73% | **0,004** |
| Job→Skill | R-GCN | +0,008 | 67% | 0,035 |
| Job→Skill | GraphSAGE | +0,007 | 60% | 0,048 |
| Job→Skill | XGBoost | +0,005 | 80% | 0,055 (hampir signifikan) |

### Kesimpulan komentar 3
- Justifikasi teoretis HGT (Hu et al., 2020) **sebagian terbukti**. Setelah di-*tuning* dengan adil, HGT adalah model graf terbaik di kedua tugas, dan **satu-satunya yang mengungguli MLP secara signifikan di tugas Job→Skill**. MLP adalah model tanpa *message passing*, sehingga selisih ini murni efek graf.
- Di tugas MK→Skill, XGBoost tetap terbaik. Penyebabnya, label dibentuk dari nama MK sehingga fitur teks MK sudah memuat jawabannya (lihat komentar 1b).
- Pola umumnya: **HGT berguna ketika fitur teks lemah dan informasi ada di struktur graf**, seperti lowongan yang hanya diketahui judulnya dan skill yang harus ditebak dari skill lain serta ko-okurensinya.

---

## Komentar 4 — Deskripsi simpul skill dan siapa yang mendeskripsikannya

### Temuan atas implementasi lama
Kami mengakui komentar ini benar. Di implementasi lama, fitur simpul Skill hanya berasal dari **nama** skill dan kategorinya. Tidak ada deskripsi skill yang sesuai dengan penggunaannya di lapangan.

### Siapa yang mendeskripsikan skill?
Dalam EduBridge-KG, skill dideskripsikan oleh tiga pihak dengan peran berbeda:

| Pihak | Sumber | Peran di graf |
|---|---|---|
| Tim (taksonomi) | kamus 115 skill + alias Indonesia–Inggris | identitas simpul Skill |
| **Kampus** | CPMK, CPL, silabus, RPS | membentuk `teaches_skill` dan **deskripsi kampus** |
| **Lapangan (industri)** | deskripsi lowongan | membentuk `requires_skill` dan **deskripsi industri** |

Kami tidak memakai CPL sebagai deskripsi skill. CPL ditulis di tingkat prodi (umum, tidak per skill) dan hanya sebagian kampus mempublikasikannya. CPMK dan silabus lebih spesifik, tetapi baru tersedia untuk 76 dari 533 MK. ITS adalah kampus dengan silabus terlengkap: 122 dari 155 busurnya berasal dari silabus.

### Perbaikan
Untuk setiap skill dikumpulkan kalimat yang menyebutnya dari dua sisi, lalu diubah menjadi embedding (rata-rata embedding kalimat):
- **Deskripsi industri:** kalimat dari lowongan, yaitu bagaimana perusahaan *memakai* skill itu.
- **Deskripsi kampus:** kalimat dari CPMK/silabus, yaitu bagaimana kampus *mengajarkan* skill itu.

### Hasil: kesenjangan makna kampus vs lapangan
Rata-rata kemiripan (kosinus) deskripsi industri dan kampus: **0,773**. Skill dengan kesenjangan makna terbesar:

| Skill | Kosinus industri vs kampus | Tafsiran |
|---|---|---|
| NLP | 0,459 | kampus: *text mining* dan analisis teks tak terstruktur; lapangan: LLM, *fine-tuning*, *prompt engineering*, aplikasi AI |
| Pengujian Hipotesis | 0,537 | kampus: uji hipotesis mean multivariat; lapangan: eksperimen dan A/B testing |
| Computer Vision | 0,615 | kampus: pengolahan citra dan sinyal (filtering, kompresi); lapangan: *image recognition*, YOLO, OpenCV |
| Analisis Deret Waktu | 0,632 | kampus: metode dan model deret waktu; lapangan: *forecasting* pendapatan, biaya, dan perencanaan bisnis |
| Analisis Spasial | 0,637 | kampus: proses Poisson spasial dan peta; lapangan: *geospatial analytics* untuk segmentasi wilayah bisnis |
| C/C++ | 0,651 | kampus: dasar pemrograman C++; lapangan: C# dan .NET (satu keluarga di taksonomi) |

Daftar lengkap ada di `outputs/deskripsi_skill_industri_vs_kampus.csv`, gambarnya di `outputs/figures/skill_industri_vs_kampus.png`.

Sebagai fitur simpul, deskripsi industri memberi PR-AUC 0,932, setara dengan nama skill (0,934). Deskripsi kampus sengaja **tidak** dipakai sebagai fitur MK→Skill, karena berasal dari teks yang sama dengan label `teaches_skill` sehingga akan membocorkan jawaban.

### Kesimpulan komentar 4
Skill yang namanya sama bisa bermakna berbeda di kampus dan di lapangan. Sekarang perbedaan itu terukur per skill dan bisa dipakai prodi sebagai masukan revisi CPMK, misalnya menambahkan konteks penerapan pada MK NLP dan Deret Waktu. Deskripsi industri tidak menaikkan skor prediksi, sehingga nilainya ada pada analisis kesenjangan, bukan pada akurasi model.

---

## Komentar 5 — Formulasi masalah Job → Skill → MK

### Perubahan formulasi
Formulasi awal hanya memprediksi MK→Skill. Sesuai saran dosen, alur penalaran yang lebih alami bagi prodi adalah:

> **Lowongan → skill apa yang dibutuhkan? → mata kuliah mana yang mengajarkannya?**

Tugas yang ditambahkan:

| Tugas | Pertanyaan | Cara evaluasi |
|---|---|---|
| T1 MK→Skill (lama) | skill apa yang diajarkan MK ini? | CV 5 fold terkelompok per nama MK |
| **T2 Job→Skill** | skill apa yang dibutuhkan lowongan ini? | busur `requires_skill` disembunyikan; lowongan hanya diketahui judulnya; ko-okurensi dihitung ulang dari data latih saja |
| **T3 Job→Skill→MK** | untuk lowongan **baru**, MK mana yang relevan? | lowongan uji tanpa busur sama sekali; MK diperingkat lewat skill yang diprediksi; NDCG@10 |
| **Penerapan** | seberapa siap tiap prodi untuk tiap peran? | matriks kesiapan prodi × peran |

### Hasil T3 — lowongan baru (cold-start)

| Model | Skill Recall@10 | Skill NDCG@10 | **MK NDCG@10** |
|---|---|---|---|
| XGBoost | 0,526 | 0,627 | **0,704** |
| MLP | 0,520 | 0,624 | 0,673 |
| GraphSAGE | 0,519 | 0,618 | 0,672 |
| HGT-tuned | 0,517 | 0,612 | 0,670 |
| R-GCN | 0,517 | 0,616 | 0,666 |
| Popularitas | 0,423 | 0,474 | 0,625 |

Untuk lowongan yang benar-benar baru (hanya judul), semua model jauh di atas popularitas (p < 0,001), dengan XGBoost terbaik. Model graf belum unggul di sini, karena lowongan baru belum punya tetangga di graf.

### Hasil penerapan — kesiapan prodi × peran
Kesiapan = rata-rata cakupan skill yang diminta lowongan peran tersebut, berbobot seberapa sering skill itu diminta. Tabel di bawah memakai versi **tercatat saja**: hanya MK yang benar-benar menyebut skill tersebut, tanpa prediksi model.

| Prodi | DA | DS | DE | MLE | BI |
|---|---|---|---|---|---|
| UPN Veteran Jatim | 0,56 | **0,66** | **0,51** | **0,48** | **0,56** |
| ITS | 0,52 | 0,56 | 0,47 | 0,38 | 0,49 |
| UIN Salatiga | 0,49 | 0,54 | 0,37 | 0,43 | 0,44 |
| UNESA | 0,45 | 0,45 | 0,33 | 0,46 | 0,37 |
| UNS | 0,43 | 0,41 | 0,27 | 0,33 | 0,38 |
| Telkom Surabaya | 0,42 | 0,43 | 0,32 | 0,34 | 0,36 |
| Telkom Bandung | 0,42 | 0,42 | 0,32 | 0,33 | 0,36 |
| Brawijaya | 0,42 | 0,43 | 0,29 | 0,35 | 0,35 |
| ITERA | 0,37 | 0,41 | 0,27 | 0,35 | 0,28 |
| UNAIR | 0,37 | 0,38 | 0,30 | 0,24 | 0,32 |
| IPB | 0,31 | 0,33 | **0,13** | **0,17** | 0,21 |
| Universitas Terbuka | **0,21** | **0,31** | 0,18 | 0,30 | **0,17** |

Versi dengan prediksi model ada di `outputs/kesiapan_prodi_x_peran.csv`, gambarnya di `outputs/figures/kesiapan_prodi_x_peran.png`.

Temuan:
- **Data Engineer dan ML Engineer adalah peran dengan kesiapan terendah** di hampir semua prodi.
- Skill yang paling sering diminta tetapi jarang muncul eksplisit di kurikulum adalah **Microsoft Excel** (diminta 63% lowongan Data Analyst), **Dashboard** (51%), **SQL** (45%), dan **Power BI** (38%).
- Ini sejalan dengan kesenjangan skill di notebook 04: kategori BI/visualisasi adalah kesenjangan terbesar di semua prodi.

Catatan penting: kesiapan diukur dari skill yang **tertulis** di nama MK atau silabus. Tools seperti Excel atau SQL sering diajarkan di dalam MK lain tanpa disebut namanya, sehingga angka ini adalah **batas bawah**, bukan penilaian mutu prodi.

### Kesimpulan komentar 5
Formulasi Job→Skill→MK diterapkan sebagai tugas tambahan dan memberi keluaran yang langsung bisa dipakai prodi: peran mana yang paling kurang disiapkan dan skill apa yang perlu ditegaskan di CPMK. Tugas MK→Skill tetap dipertahankan sebagai fondasi, karena jalur Job→Skill→MK membutuhkan busur MK→Skill yang lengkap.

---

## Kesimpulan akhir

1. **Pertanyaan penelitian (apakah HGT unggul?) — jawabannya bergantung pada tugas.** HGT bawaan tidak unggul. Setelah di-*tuning* dengan adil (koneksi residual adalah kuncinya), HGT menjadi model graf terbaik dan unggul signifikan di tugas Job→Skill, tetapi kalah dari XGBoost di tugas MK→Skill dan cold-start.
2. **Mengapa model berbasis teks kuat di MK→Skill:** label dibentuk kamus dari nama MK, sehingga fitur teks MK sudah memuat jawabannya. Ini kami laporkan terbuka sebagai keterbatasan, sekaligus menjadi alasan pentingnya gold set dan uji pada label silabus.
3. **Nilai utama knowledge graph** ada pada penalaran lintas jalur: Job→Skill→MK, peta kesiapan prodi × peran, dan kesenjangan makna skill antara kampus dan lapangan. Hal-hal ini tidak bisa dilakukan oleh model tabular biasa.
4. **Data sudah divalidasi:** gold set 4 penilai, presisi 98% (nama MK) dan 81% (silabus), dan hasil tidak sensitif terhadap label yang salah.

## Keterbatasan yang masih terbuka
- Lowongan 474, masih di bawah target awal 500–800. Dua pengambilan berjarak 12 hari belum cukup untuk analisis tren.
- Silabus/CPMK baru tersedia untuk 76 dari 533 MK, sehingga sebagian besar label masih dari nama MK.
- Label `requires_skill` belum divalidasi dengan gold set.
- Matriks kesiapan mengukur skill yang tertulis, bukan yang benar-benar diajarkan; perlu konfirmasi dari pihak prodi.

## Peta berkas bukti

| Komentar | Notebook | Keluaran |
|---|---|---|
| 1 | 05 §1, 04 §11 | `gold_agreement_lengkap.csv`, `gold_presisi_wilson.csv`, `oof_per_sumber_label.csv`, `gold_clean_benchmark.csv`, `gold_noise_detection.csv`, `figures/gold_validation.png` |
| 2 | 05 §2, §4 | `uji_resolusi_alias.csv`, `uji_resolusi_alias_detail.csv`, `ablasi_fitur_skill_v2_ringkas.csv`, `figures/ablasi_fitur_skill_v2.png` |
| 3 | 05 §3, §6b; 04 §6 | `hgt_tuning_grid.csv`, `hgt_best_config.json`, `benchmark_mk_skill_dengan_hgt_tuned.csv`, `benchmark_job_skill.csv`, `uji_signifikansi_wilcoxon.csv`, `figures/benchmark.png` |
| 4 | 05 §4 | `deskripsi_skill_industri_vs_kampus.csv`, `figures/skill_industri_vs_kampus.png` |
| 5 | 05 §5, §5b; 04 §9 | `benchmark_job_skill_mk_coldstart.csv`, `kesiapan_prodi_x_peran*.csv`, `kesiapan_skill_kurang_per_prodi_peran.csv`, `figures/benchmark_job_skill_mk.png`, `figures/kesiapan_prodi_x_peran.png`, `figures/skill_gap_heatmap.png` |
