# Glosarium Istilah Laporan EduBridge-KG

Pakai istilah di kolom **Dipakai** secara konsisten di seluruh laporan, notebook, dan presentasi. Istilah asing ditulis sekali dalam kurung saat pertama muncul, setelah itu cukup istilah Indonesianya.

## Graf

| Dipakai | Jangan dipakai | Catatan |
|---|---|---|
| graf | graph, grafik | "grafik" hanya untuk plot/diagram |
| graf pengetahuan heterogen | heterogeneous knowledge graph, HKG | sebut nama inggrisnya sekali di Pendahuluan |
| simpul | node, vertex, titik | |
| jenis simpul | tipe node, node type | ada 4: `Program_Studi`, `Mata_Kuliah`, `Job_Role`, `Skill` |
| busur | edge, link, sisi, tautan, relasi | |
| jenis busur | tipe relasi, relation type, edge type | ada 9 (5 utama + 4 busur balik) |
| busur balik | reverse edge, rev edge | nama teknisnya `rev_*` |
| prediksi busur | link prediction, prediksi tautan | sebut "(link prediction)" sekali |
| fitur simpul | node feature, atribut | |
| tetangga | neighbor | |
| derajat | degree | |
| penerusan pesan | message passing | |
| heterofili / homofili | heterophily / homophily | |
| sentralitas | centrality | *betweenness centrality* boleh dalam bahasa Inggris |
| oklusi busur | edge occlusion | metode penjelasan: hapus satu busur, ukur turunnya skor |
| komponen terhubung | connected component | |

## Data dan domain

| Dipakai | Jangan dipakai | Catatan |
|---|---|---|
| program studi (prodi) | prodi/program studi bergantian tanpa definisi | jenis simpul: `Program_Studi` |
| mata kuliah (MK) | course | jenis simpul: `Mata_Kuliah` |
| lowongan | job posting, iklan kerja, pekerjaan | jenis simpul: `Job_Role` |
| peran | role, klaster peran (boleh) | DA, DS, DE, MLE, BI |
| skill | keterampilan, kompetensi | konsisten "skill" (sesuai nama simpul), tidak dicetak miring |
| kamus skill | taksonomi (boleh untuk struktur kategori), dictionary | |
| penilai | anotator, annotator, rater | |
| gold set | gold standard | |
| ground truth | label kebenaran | |
| kesiapan prodi | readiness | |

## Pelatihan dan evaluasi

| Dipakai | Jangan dipakai | Catatan |
|---|---|---|
| lipatan | fold | "validasi silang 5 lipatan terkelompok" |
| seed | benih | |
| data latih / data validasi / data uji | train / val / test set | |
| pelatihan | training | |
| lapisan | layer | |
| koneksi residual | residual connection, skip connection | |
| over-smoothing | penghalusan berlebih | istilah teknis, tidak diterjemahkan |
| penghentian dini | early stopping | |
| sampel negatif | negative sampling | |
| HGT-tuned | HGT terbaik, HGT optimal | nama model hasil tuning |
| lowongan baru (cold-start) | cold start saja | |

## Penulisan angka

- Desimal memakai koma: 0,934 (bukan 0.934).
- Ribuan memakai titik: 4.876 (bukan 4,876).
- Nama metrik tidak diterjemahkan: PR-AUC, ROC-AUC, Hits@10, MRR, NDCG@10.
- Nama jenis simpul dan jenis busur ditulis persis seperti di kode: `Mata_Kuliah`, `teaches_skill`.

## Cetak miring

Istilah asing yang tidak diterjemahkan dicetak miring (misalnya *embedding*, *seed*, *over-smoothing*, *gold set*, *ground truth*, *cold-start*, *regex*). Nama model, nama metrik, nama jenis simpul/busur, nama skill, dan judul referensi tidak dicetak miring kecuali aturan APA.
