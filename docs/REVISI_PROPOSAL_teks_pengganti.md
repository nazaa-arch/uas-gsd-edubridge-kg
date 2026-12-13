# Teks pengganti untuk revisi proposal EduBridge-KG

Cara pakai: cari bagian yang disebut di judul tiap blok, hapus teks lama, tempel teks baru.
Tanda **[RENCANA]** berarti hal itu belum dikerjakan; jangan diubah menjadi bentuk lampau sebelum benar-benar selesai.
Tanda **[CEK]** berarti perlu diverifikasi dulu sebelum dikirim.

---

## 1. Deskripsi Rumusan masalah: paragraf pertama (ganti)

Prodi S1 Sains Data di Indonesia terus bertambah dan wajib menerapkan Outcome-Based Education (OBE) serta prinsip link and match dengan dunia kerja. Laporan global menunjukkan permintaan skill AI dan big data termasuk yang tumbuh tercepat (World Economic Forum, 2025), dan lowongan yang meminta skill AI generatif meningkat tajam dalam beberapa tahun terakhir (Lightcast, 2025; Indeed Hiring Lab, 2025). Kurikulum yang ditinjau tiap 4–5 tahun berisiko tertinggal dari kebutuhan tersebut. Data kami merupakan potret satu waktu (1 Desember 2026), sehingga yang kami tunjukkan adalah kesenjangan saat ini, bukan tren perubahan.

**[CEK]** Baca sumber aslinya sebelum mengutip angka. Kalimat "tumbuh pesat", "masa tunggu kerja", dan "capaian IKU" di paragraf Urgensi belum punya sumber: beri rujukan atau hapus.

## 2. Deskripsi Rumusan masalah: tambahkan satu paragraf formulasi

Formulasi masalah. Graf menghubungkan lowongan, skill, dan mata kuliah (Job_Role → Skill ← Mata_Kuliah). Hubungan Job_Role → Skill diperoleh langsung dari teks lowongan yang menyebut persyaratan secara eksplisit, sehingga tidak diprediksi dan dipakai sebagai sinyal kebutuhan pasar. Hubungan Mata_Kuliah → Skill bersifat tidak lengkap karena dokumen kurikulum jarang menuliskan skill secara eksplisit; inilah yang diprediksi. Dari skill yang diminta industri, kami memeringkat mata kuliah yang kemungkinan mencakupnya tetapi belum tercatat, lalu merangkumnya per program studi untuk menunjukkan kesenjangan.

## 3. Tantangan (tambahkan di akhir paragraf)

Label bukan penilaian manusia. Hubungan teaches_skill dan requires_skill diperoleh dari kamus skill dengan pencocokan pola pada teks, dan banyak label teaches_skill hanya berasal dari nama mata kuliah. Mutu label akan dinilai dengan gold set ±150 pasangan (MK, skill) yang dinilai dua anotator secara independen, dengan precision dan Cohen's kappa sebagai ukuran **[RENCANA]**. Karena pasangan tanpa tautan berarti "belum tercatat", bukan "pasti tidak diajarkan", tugas ini diperlakukan sebagai positive-unlabeled, dan hasil dibaca sebagai kemampuan memulihkan tautan yang disembunyikan.

## 4. Kebaruan (ganti kalimat)

Kebaruan EduBridge-KG: penyelarasan semantik (kamus skill yang disusun dengan bantuan LLM dan sentence embedding) digabung dengan penyelarasan struktural (HGT pada graf heterogen), lalu ditutup dengan simulasi what-if (counterfactual intervention) untuk melihat perubahan skor kecocokan prodi–pasar kerja bila skill tertentu ditambahkan. Simulasi ini dilakukan pada model dan bukan bukti sebab-akibat.

## 5. Tujuan penelitian (ganti butir pertama dan kedua)

- Membangun dataset mandiri: kurikulum S1 Sains Data dari 12 kampus (UNESA, ITS, UNAIR, IPB, UPN "Veteran" Jatim, ITERA, UNS, Universitas Terbuka, UIN Salatiga, Universitas Brawijaya, Telkom Surabaya, Telkom Bandung; 533 mata kuliah setelah penyaringan) dan 294 lowongan kerja Data & AI Indonesia berdeskripsi lengkap dari 1.870 baris mentah, lengkap dengan kartu dataset.
- Menyusun taksonomi 115 hard skill (6 kategori) dengan padanan istilah Indonesia–Inggris, disusun dengan bantuan LLM, lalu mengekstrak relasi MK–Skill dan Job–Skill.

Butir 3 (graf): "4 tipe simpul, 5 tipe relasi" tetap benar; tambahkan "(9 tipe di HeteroData setelah busur balik)".
Butir 5 (counterfactual): ganti "mengukur persentase kenaikan skor kecocokan terhadap pasar kerja" dengan "melaporkan persentase kenaikan skor kecocokan pada model (simulasi)".

## 6. Referensi (ganti seluruh baris "Rujukan metode" dan tambahkan)

Hapus kedua baris "Rujukan metode (prosiding)" yang ganda, lalu tambahkan sebagai referensi bernomor:

6. Hu, Z., Dong, Y., Wang, K., & Sun, Y. (2020). Heterogeneous Graph Transformer. Proceedings of The Web Conference 2020. https://doi.org/10.1145/3366423.3380027
7. World Economic Forum. (2025). The Future of Jobs Report 2025. https://www.weforum.org/publications/the-future-of-jobs-report-2025/
8. Lightcast. (2025). The generative AI job market: 2025 data insights. https://lightcast.io/resources/blog/the-generative-ai-job-market-2025-data-insights
9. Indeed Hiring Lab. (2025, 27 Februari). AI at work: The rise of the GenAI consultant. https://www.hiringlab.org/2025/02/27/ai-at-work-rise-of-the-genai-consultant/

**[CEK]** Entri 7–9 berasal dari hasil pencarian, belum dibaca dari dokumen aslinya. Periksa judul, tahun, dan angka sebelum dipakai.
Baris "Lihat GNN Design Space pada tautan ini": ganti dengan entri pustaka lengkap (kemungkinan You dkk., 2020, **[CEK]**), atau hapus.
Kutip Hu (2020) juga di Pertanyaan penelitian dan di Alasan GNN.

## 7. Sumber dataset A: kurikulum (ganti judul dan daftar)

A. Kurikulum S1 Sains Data (12 kampus), sudah dikumpulkan

Enam kampus inti (UNESA, ITS, UNAIR, IPB, UPN "Veteran" Jatim, ITERA) tetap dengan tautan sumber yang sudah tertulis. Tambahkan enam kampus perluasan:
- UNS: sd.fatisda.uns.ac.id/kurikulum (kurikulum 2023)
- Universitas Terbuka: Katalog Non-Pendas UT 2024/2025 (PDF)
- UIN Salatiga: Dokumen Kurikulum Sains Data 2023 (PDF)
- Universitas Brawijaya: statistika.ub.ac.id/s1-sainsdata/kurikulum
- Telkom University Surabaya: bds-sby.telkomuniversity.ac.id/kurikulum
- Telkom University Bandung: bds.telkomuniversity.ac.id/kurikulum-reguler

Halaman yang dilindungi pemeriksaan anti-bot tidak diakses secara otomatis; berkasnya disimpan manual lewat browser.

Paragraf "Teknik": ganti kalimat terakhir dengan: "Mata kuliah yang hanya berisi nama diberi skill dari nama tersebut (bobot rendah bila tidak ada silabus); hanya 76 dari 533 mata kuliah memiliki silabus atau RPS. Capaian pembelajaran (CPMK/CPL) dan silabus dipakai sebagai bukti utama tautan mata kuliah–skill bila tersedia **[RENCANA: cek berapa kampus yang memuat CPMK/CPL di data mentah]**."

## 8. Sumber dataset B: lowongan (ganti seluruh bagian)

B. Lowongan kerja Data & AI Indonesia

- Sumber: Indeed (python-jobspy), JobStreet Indonesia (Playwright, dibatasi 2 halaman per pencarian karena pemeriksaan anti-bot mulai halaman 3), dan berkas gabungan awal tim (Indeed, LinkedIn, Glassdoor). LinkedIn dan Glassdoor praktis tidak memberi deskripsi lengkap.
- Penyaringan: dari 1.870 baris mentah, 912 judul tidak relevan, 495 duplikat (judul + perusahaan + kota), 139 deskripsi kurang dari 300 karakter, dan 30 di luar Indonesia, sehingga tersisa 294 lowongan.
- Target awal 500–800 tidak tercapai; 294 cukup untuk permintaan skill per prodi tetapi tidak untuk klaim per peran. Data adalah potret satu waktu (1 Desember 2026).

## 9. Sumber dataset C: ekstraksi relasi (ganti seluruh bagian)

C. Ekstraksi relasi

Kamus 115 hard skill (6 kategori) disusun sendiri dengan bantuan LLM, dari istilah yang muncul di lowongan dan kurikulum, dengan padanan istilah Indonesia–Inggris; kamus belum dipetakan ke taksonomi baku seperti ESCO atau O*NET **[RENCANA]**. Pencocokan pola (regex) pada nama dan deskripsi MK serta deskripsi lowongan menghasilkan teaches_skill dan requires_skill.

Perbedaan kedua relasi sengaja dijelaskan. Lowongan menyebut persyaratan secara eksplisit dan sudah dilengkapi kategori peran (role_cluster), sehingga requires_skill pada dasarnya membaca apa yang tertulis. Dokumen kurikulum umumnya menuliskan capaian, bukan skill, sehingga teaches_skill adalah kesimpulan (inferensi) dan lebih lemah. Karena itu teaches_skill diberi bobot kepercayaan (1,0 bila skill ada di nama MK; 0,8 atau 0,6 bila hanya di silabus, bergantung jumlah sebutan) dan menjadi sasaran prediksi, bukan masukan yang dianggap pasti.

Deskripsi tambahan dari LLM untuk mata kuliah yang hanya bernama, bila dipakai, hanya menjadi fitur opsional yang diuji lewat ablasi; ia bukan sumber label **[RENCANA]**.

co_occurs_with dibentuk otomatis lewat PMI dari edges_job_skill.csv (PMI > 0, minimal 5 lowongan; 1.035 pasangan).

## 10. Aspek khusus dari dataset (ganti angka)

Angka di bawah dihitung dari data aktual.
- Sparsity: matriks MK×Skill = 533×115 = 61.295 pasangan dengan 674 busur (rata-rata ±1,3 skill/MK; 78 MK tanpa skill terdeteksi) → sparsity 98,9%. Matriks Job×Skill = 294×115 dengan 3.101 busur → sparsity 90,8%.
- Imbalanced: rasio busur positif : negatif alami pada MK–Skill ≈ 1 : 90. Saat latih dipakai negative sampling 1 : 1; evaluasi memakai PR-AUC sebagai metrik utama, ROC-AUC, serta peringkat penuh (Hits@10, MRR). Klaster peran: DA 117, MLE 90, DE 39, DS 31, BI 17.
- Outlier & sebaran: derajat skill long-tail (Statistika, Analitik Data, SQL, Python mendominasi). 37 skill hanya muncul di lowongan dan tidak terhubung ke MK mana pun.
- Lain-lain: sebagian kurikulum hanya memuat nama MK; teks campuran Indonesia–Inggris sehingga dipakai encoder multibahasa. Telkom Bandung dan Surabaya hampir identik (37 dari 39 nama MK sama).

## 11. Ontologi: jumlah simpul (ganti)

4 jenis simpul: Program_Studi (12), Mata_Kuliah (533), Job_Role (294 lowongan), Skill (115); total 954 simpul.

## 12. Fitur simpul (tambahkan, menjawab catatan "kenapa memaksakan fitur embedding")

Fitur embedding teks bukan keharusan, melainkan hipotesis yang diuji. Alasannya: (a) 37 dari 115 skill tidak memiliki tautan teaches_skill, sehingga tanpa fitur model tidak punya apa pun untuk mempelajarinya dari sisi kurikulum, sedangkan embedding nama membuat "Deep Learning" dapat meminjam informasi dari "Machine Learning"; (b) mata kuliah dan lowongan berbahasa campuran Indonesia–Inggris, dan embedding multibahasa menyatukan keduanya di ruang yang sama; (c) fitur berbasis teks memungkinkan node baru (mis. kampus atau MK baru) dinilai tanpa melatih ulang, yang tidak mungkin dengan embedding ID murni. Kelemahannya diakui: nama skill hanya 1–3 kata dan 76 MK saja yang punya deskripsi. Karena itu diuji ablasi tiga varian fitur pada model yang sama: (1) ID/embedding yang dilatih saja, (2) kategori one-hot saja, (3) embedding teks + kategori. Bila (3) tidak lebih baik, fitur teks disederhanakan. Program_Studi tetap memakai embedding ID karena tidak ada teks yang bermakna.

## 13. Desain pra-proses (ganti angka dan alasan)

Baris Program_Studi: Embedding(12, 64) → Linear(64→128) + LayerNorm + GELU.
Alasan pra-proses, poin ke-2 (ganti): "Embedding multibahasa menempatkan istilah Indonesia dan Inggris yang bermakna sama berdekatan, sehingga MK dan lowongan berada di ruang semantik yang sama; penyatuan penulisan skill sudah dilakukan kamus, sedangkan embedding dipakai sebagai fitur awal (lihat Fitur simpul)."
Poin ke-3: ganti "±1.100 simpul" dengan "954 simpul".

## 14. Pilihan aktivasi GELU (tambahkan di Alasan desain pra-proses; menjawab "kenapa GELU, bukan ReLU")

GELU dipakai pada proyeksi fitur karena merupakan aktivasi standar pada arsitektur berbasis transformer dan kurvanya mulus: nilai negatif kecil diredam, bukan langsung dipotong menjadi nol seperti pada ReLU, sehingga gradien tetap mengalir di sekitar nol dan risiko "neuron mati" lebih kecil. Pada graf sekecil ini perbedaannya diperkirakan kecil dan tidak diklaim sebagai keunggulan. Decoder memakai ReLU karena berupa MLP sederhana. Pilihan aktivasi {ReLU, GELU} dimasukkan ke ruang tuning agar keputusannya berdasar hasil validasi **[RENCANA]**.

## 15. Alasan GNN, poin pertama (ganti)

Graf bersifat heterogen (4 tipe simpul, 9 tipe relasi). HGT (Hu dkk., 2020) memakai parameter dan atensi yang bergantung pada tipe simpul dan relasi sehingga dapat membedakan "MK mengajarkan skill" dari "lowongan membutuhkan skill" tanpa meta-path manual, dan bobot atensinya dapat ditafsirkan. Karena grafnya kecil, keunggulan HGT tidak diasumsikan: HGT dibandingkan dengan R-GCN, GraphSAGE, dan MLP/XGBoost pada pembagian data yang sama dengan 5 seed.

## 16. Langkah pengerjaan (ganti langkah 1, 3, dan 5)

1. Akuisisi: kurikulum 12 kampus dan 294 lowongan berdeskripsi (Indeed, JobStreet, berkas gabungan awal); simpan ke data/raw/ dengan lapisan sandi, naza, final, dan susun kartu dataset.
3. Ekstraksi skill: kamus 115 skill (disusun dengan bantuan LLM), ekstraksi relasi MK–Skill dan Job–Skill dengan regex, PMI untuk co_occurs_with, sentence embedding 384-d, dan gold set untuk menilai ketepatan label **[RENCANA]**.
5. Pembagian data: validasi silang 5-lipat yang dikelompokkan menurut nama mata kuliah ternormalisasi, agar MK kembar antarkampus (mis. Telkom Bandung dan Surabaya) tidak terpisah antara data latih dan uji; busur teaches_skill pada lipatan uji beserta busur baliknya disembunyikan; negative sampling 1:1 pada data latih. Dengan hanya 674 busur positif, metrik dilaporkan sebagai rerata ± simpangan baku lintas lipatan dan seed.

## 17. Metrik dan Kategori (ganti kalimat counterfactual)

"Simulasi counterfactual juga dijalankan pada graf yang sama tanpa melatih ulang" tetap, lalu tambahkan: "Hasilnya adalah simulasi pada model dan tidak diklaim sebagai bukti sebab-akibat."

## 18. Sisa template dan administrasi

- Baris "Revisi? Ya / Tidak": pilih **Ya** dan hapus teks petunjuk dalam tanda kurung.
- URL Github: ganti dengan https://github.com/nazaa-arch/uas-gsd-edubridge-kg (dataset: https://github.com/nazaa-arch/edubridge-kg-dataset).
- Baris "Deskripsi awal fitur dataset" dan "Ilustrasi" terbaca kosong; periksa apakah itu gambar/tabel yang memang ada.
