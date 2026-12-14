"""Isi template laporan akhir GSD dengan hasil EduBridge-KG. Semua tabel angka dibaca dari outputs/ agar tidak salah ketik.

Pemakaian (dari folder repo, setelah notebook 04, 05, dan scripts/ena_laporan.py dijalankan):
    python scripts/build_laporan.py GSD_Template-Laporan.docx docs/Laporan_Akhir_EduBridge-KG.docx
"""
import json, re, sys, copy
from pathlib import Path
import pandas as pd
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

REPO = Path(__file__).resolve().parent.parent
OUT, FIG = REPO / "outputs", REPO / "outputs" / "figures"
TPL = Path(sys.argv[1]); DST = Path(sys.argv[2])
FONT = "Times New Roman"
d = docx.Document(TPL)
R05 = json.load(open(OUT / "ringkasan_05.json", encoding="utf-8"))
ENA = json.load(open(OUT / "ena_ringkasan.json", encoding="utf-8"))

num = lambda x, n=3: f"{x:.{n}f}".replace(".", ",")
fmt = lambda x: f"{int(x):,}".replace(",", ".")
def dec_str(s):  # "0.934 ± 0.019" -> "0,934 ± 0,019"
    return re.sub(r"(\d)\.(\d)", r"\1,\2", str(s))

# ---------- istilah asing dicetak miring otomatis (konsisten di seluruh dokumen) ----------
ITALIC = ["sentence embedding", "embedding", "seed", "over-smoothing", "cold-start", "gold set", "ground truth", "silver standard",
          "link prediction", "message passing", "regex", "betweenness centrality", "betweenness", "fine-tuning", "prompt engineering",
          "forecasting", "edge occlusion", "wrangling", "scraping", "placeholder", "out-of-fold", "grid", "dropout", "learning rate",
          "knowledge graph", "Exploratory Network Analysis", "Heterogeneous Graph Transformer", "Heterogeneous Knowledge Graph", "counterfactual",
          "what-if", "early stopping", "negative sampling", "disjoint training", "skill-gap", "tools", "graph neural network", "weight decay", "nice to have", "benchmark", "long-tail", "A/B testing",
          "text mining", "geospatial analytics", "image recognition", "signed-rank", "prevalence", "one-hot", "headless", "Mean Reciprocal Rank"]
IT_RE = re.compile(r"(?<![\w`/_-])(" + "|".join(sorted(map(re.escape, ITALIC), key=len, reverse=True)) + r")(?![\w`_-])", re.IGNORECASE)
TOK = re.compile(r"(\*\*.+?\*\*|`.+?`|_\{.+?\}_)")


def set_font(run, size=11, bold=None, italic=None, mono=False, color=None):
    f = "Consolas" if mono else FONT
    run.font.name = f; run.font.size = Pt(size)
    rpr = run._element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), f)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)


def add_text(p, text, size=11, bold=False, auto_italic=True):
    for part in TOK.split(text):
        if not part: continue
        if not auto_italic and not part.startswith(("**", "`", "_{")):
            set_font(p.add_run(part), size, bold, False); continue
        if part.startswith("**") and part.endswith("**"):
            add_text(p, part[2:-2], size, True, auto_italic)
        elif part.startswith("`") and part.endswith("`"):
            set_font(p.add_run(part[1:-1]), size - 1, bold, False, mono=True)
        elif part.startswith("_{") and part.endswith("}_"):   # miring manual
            set_font(p.add_run(part[2:-2]), size, bold, True)
        else:
            add_text_plain(p, part, size, bold)


def add_text_plain(p, text, size, bold):
    pos = 0
    for m in IT_RE.finditer(text):
        if m.start() > pos: set_font(p.add_run(text[pos:m.start()]), size, bold, False)
        set_font(p.add_run(m.group(0)), size, bold, True); pos = m.end()
    if pos < len(text): set_font(p.add_run(text[pos:]), size, bold, False)


def newp(cell):
    ps = cell.paragraphs
    if len(ps) == 1 and not ps[0].runs and not cell.tables: return ps[0]
    return cell.add_paragraph()


def para(cell, text="", size=11, bold=False, align="justify", space_after=4, indent=None, first=False, keep=False, auto_italic=True):
    p = cell.paragraphs[0] if first else newp(cell)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    pf = p.paragraph_format; pf.space_after = Pt(space_after); pf.space_before = Pt(0); pf.line_spacing = 1.15
    if keep: pf.keep_with_next = True
    if indent is not None: pf.left_indent = Cm(indent[0]); pf.first_line_indent = Cm(indent[1])
    add_text(p, text, size, bold, auto_italic)
    return p


def items(cell, lst, numbered=True, level=0):
    for i, t in enumerate(lst, 1):
        mark = f"{i}." if numbered else "•"
        if level: mark = f"{chr(96 + i)}." if numbered else "–"
        L = 0.6 + 0.6 * level
        para(cell, f"{mark}\t{t}", indent=(L, -0.6), space_after=2)
        p = cell.paragraphs[-1]; p.paragraph_format.tab_stops.add_tab_stop(Cm(L))


CAP = {"Gambar": 0, "Tabel": 0}


def caption(cell, kind, text):
    CAP[kind] += 1
    p = para(cell, f"**{kind} {CAP[kind]}.** {text}", size=10, align="center", space_after=6, keep=(kind == "Tabel"))
    return CAP[kind]


def image(cell, path, width_cm, text):
    p = newp(cell); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    return caption(cell, "Gambar", text)


def shade(cell, hexcol):
    tcPr = cell._element.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcol); tcPr.append(sh)


def table(cell, header, rows, widths, text, size=9.5, bold_rows=()):
    n = caption(cell, "Tabel", text)
    t = cell.add_table(rows=1 + len(rows), cols=len(header)); t.style = d.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]; c.paragraphs[0].text = ""; shade(c, "D9E2F3")
        para(c, h, size=size, bold=True, align="center", space_after=0, first=True)
    for i, r in enumerate(rows, 1):
        for j, v in enumerate(r):
            c = t.rows[i].cells[j]
            para(c, str(v), size=size, bold=(i - 1) in bold_rows, align="left" if j == 0 else "center", space_after=0, first=True)
    for row in t.rows:
        for j, w in enumerate(widths): row.cells[j].width = Cm(w)
        trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
    hdr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); hdr.append(th)
    cell.add_paragraph().paragraph_format.space_after = Pt(2)
    return n


def code(cell, text):
    for line in text.strip("\n").split("\n"):
        p = cell.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Cm(0.4)
        set_font(p.add_run(line if line else " "), 8.5, mono=True)
        pPr = p._p.get_or_add_pPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "F2F2F2"); pPr.append(sh)
    cell.add_paragraph().paragraph_format.space_after = Pt(2)


def clear(cell):
    for p in cell.paragraphs[1:]: p._p.getparent().remove(p._p)
    for t in cell.tables: t._tbl.getparent().remove(t._tbl)
    p = cell.paragraphs[0]
    for r in list(p.runs): r._r.getparent().remove(r._r)
    return cell


def heading(cell, text):
    return para(cell, f"**{text}**", space_after=3, align="left", keep=True)


T = d.tables
# ====================== IDENTITAS ======================
ident = ["2024A", "Muhammad Naza Firmansyah (24031554164)", "Arif Raharjo (24031554221)", "Mohammad Tyas Subianto (24031554077)",
         "Sandi Ardi Prayitno (24031554037)", "https://github.com/nazaa-arch/uas-gsd-edubridge-kg"]
for r, v in zip(T[0].rows, ident):
    c = clear(r.cells[1]); para(c, v, align="left", first=True, space_after=0, auto_italic=False)

info = ["EduBridge-KG: Penyelarasan Semantik-Struktural Kurikulum Pendidikan Tinggi dan Pasar Kerja Berbasis LLM-Enriched Heterogeneous Knowledge Graph dengan Counterfactual Intervention Analysis",
        "Link Prediction (prediksi busur `teaches_skill` dan `requires_skill`)", "Tidak"]
for r, v in zip(T[1].rows, info):
    c = clear(r.cells[1]); para(c, v, align="left", first=True, space_after=0, auto_italic=False)

# ====================== PENDAHULUAN ======================
c = clear(T[2].rows[1].cells[1])
LB = [
    "Perubahan kebutuhan skill di dunia kerja menjadi salah satu pertimbangan utama dalam meninjau kurikulum S1 Sains Data. World Economic Forum (2025) memperkirakan AI dan big data termasuk kelompok skill dengan pertumbuhan kebutuhan tercepat hingga 2030. Lightcast (2025) dan Indeed Hiring Lab (2025) juga mencatat peningkatan penyebutan AI generatif dalam lowongan yang mereka analisis. Di sisi lain, kajian literatur menunjukkan kesenjangan antara skill yang diperoleh di perguruan tinggi dan yang diminta pasar kerja masih menjadi masalah yang berulang (Aljohani dkk., 2022).",
    "Bagi program studi (prodi), persoalannya bukan hanya mengetahui skill apa yang sering muncul di lowongan, tetapi juga menelusuri mata kuliah (MK) mana yang sudah membahasnya. Penelusuran ini sulit dilakukan secara manual karena tiga hal. Pertama, sebagian besar dokumen kurikulum hanya memuat nama MK; dari 533 MK yang dikumpulkan, hanya 76 yang memiliki silabus, RPS, atau deskripsi. Kedua, istilah untuk skill yang sama berbeda-beda, misalnya \"ML\", \"pembelajaran mesin\", dan \"machine learning\". Ketiga, hubungan yang relevan tidak berdiri sendiri: satu lowongan meminta rata-rata sepuluh skill dari tiga hingga empat kategori, skill saling muncul bersama, dan MK saling terkait lewat prasyarat.",
    "Pencocokan kata atau kemiripan teks dapat menemukan kandidat awal, tetapi tidak menggambarkan struktur hubungan tersebut. Karena itu, penelitian ini memodelkan prodi, MK, lowongan, dan skill sebagai satu graf pengetahuan heterogen (Heterogeneous Knowledge Graph) bernama EduBridge-KG. Graf pengetahuan banyak dipakai untuk menghubungkan data pendidikan dan ketenagakerjaan (Fettach dkk., 2022) karena dapat menyatukan entitas berbeda jenis dalam satu struktur (Ji dkk., 2022). Untuk belajar dari struktur ini digunakan graph neural network (GNN) (Wu dkk., 2021; Zhou dkk., 2020), khususnya Heterogeneous Graph Transformer (HGT) yang dirancang untuk graf dengan banyak jenis simpul dan jenis busur (Hu dkk., 2020).",
    "Sejak proposal, formulasi masalah diperluas sesuai masukan dosen. Proposal hanya memprediksi busur `teaches_skill` (MK → Skill). Alur penalaran yang lebih alami bagi prodi adalah Job → Skill → MK (lowongan → skill → mata kuliah): skill apa yang dibutuhkan sebuah lowongan, lalu MK mana yang mengajarkannya. Karena itu laporan ini mengevaluasi tiga tugas: MK → Skill, Job → Skill, dan Job → Skill → MK untuk lowongan baru (cold-start), lalu menerapkannya untuk menyusun matriks kesiapan prodi × peran pekerjaan.",
    "Tantangan lain ada pada mutu label. Busur `teaches_skill` dibentuk otomatis dengan kamus skill (regex), bukan oleh pakar, sehingga ground truth perlu divalidasi. Validasi dilakukan dengan gold set 150 pasangan MK–Skill yang dinilai oleh empat penilai. Dataset lowongan juga diperbarui dengan pengambilan kedua (13 Desember 2026) sehingga mencakup 474 lowongan, termasuk 26 lowongan magang. Hasil penelitian menggambarkan kebutuhan skill dalam sampel lowongan, bukan tren pasar kerja jangka panjang.",
]
para(c, LB[0], first=True)
for x in LB[1:]: para(c, x)

c = clear(T[2].rows[2].cells[1])
para(c, "Sejauh mana Heterogeneous Graph Transformer (HGT) mampu memprediksi busur skill pada graf pengetahuan heterogen kurikulum–lowongan (MK → Skill dan Job → Skill), dibandingkan dengan model graf lain (R-GCN, GraphSAGE) dan model tanpa graf (MLP, XGBoost), dan dalam kondisi apa struktur graf memberi nilai tambah?", first=True)

c = clear(T[2].rows[3].cells[1])
heading(c, "Rumusan masalah")
items(c, [
    "Bagaimana menyusun graf pengetahuan heterogen yang menghubungkan kurikulum 12 prodi S1 Sains Data dengan lowongan Data/AI di Indonesia melalui simpul Skill, dan seberapa tepat label busur yang dibentuk otomatis?",
    "Bagaimana kinerja HGT dibandingkan R-GCN, GraphSAGE, MLP, dan XGBoost pada tiga tugas prediksi busur: MK → Skill, Job → Skill, dan Job → Skill → MK untuk lowongan baru?",
    "Bagaimana hasil prediksi dapat dipakai prodi untuk mengukur kesiapan terhadap tiap peran pekerjaan dan menemukan skill yang kurang?",
])
heading(c, "Tujuan")
items(c, [
    "Menyusun dataset 533 MK dari 12 prodi S1 Sains Data dan 474 lowongan Data/AI Indonesia (pengambilan 1 dan 13 Desember 2026), lengkap dengan kamus 115 skill dalam enam kategori.",
    "Membangun graf pengetahuan heterogen dengan 4 jenis simpul dan 9 jenis busur, dengan sentence embedding multibahasa sebagai fitur simpul.",
    "Memvalidasi ground truth `teaches_skill` dengan gold set empat penilai dan menguji apakah model hanya meniru aturan kamus.",
    "Melatih dan membandingkan HGT (termasuk HGT yang di-tuning pada data validasi) dengan R-GCN, GraphSAGE, MLP, dan XGBoost pada tiga tugas, lengkap dengan uji signifikansi.",
    "Menafsirkan hasil melalui oklusi busur (edge occlusion), peta skill-gap, kesenjangan makna skill antara kampus dan lapangan, matriks kesiapan prodi × peran, serta simulasi counterfactual.",
])

# ====================== METODOLOGI ======================
c = clear(T[3].rows[1].cells[1])
E = ENA
para(c, f"Dataset final EduBridge-KG disusun dari dua sumber: dokumen kurikulum S1 Sains Data dan lowongan bidang Data/AI di Indonesia. Dataset disimpan di repositori terpisah `edubridge-kg-dataset` (submodule `data/`) berisi data mentah, 7 CSV bersih, dan berkas `hetero_graph.pt` (PyTorch Geometric `HeteroData`; Fey & Lenssen, 2019).", first=True)
items(c, [
    "**Kurikulum:** 12 prodi (UNESA, ITS, UNAIR, IPB, UPN \"Veteran\" Jawa Timur, ITERA, UNS, Universitas Terbuka, UIN Salatiga, Universitas Brawijaya, Telkom University Surabaya, Telkom University Bandung). Diambil dari halaman kurikulum (requests, BeautifulSoup, Playwright) dan dokumen PDF (PyMuPDF). Setelah pembersihan tersisa 533 MK (370 wajib, 163 pilihan); 76 MK memiliki silabus, RPS, atau deskripsi.",
    f"**Lowongan:** Indeed (python-jobspy) dan JobStreet Indonesia (Playwright), dua kali pengambilan: 1 Desember 2026 (259 lowongan) dan 13 Desember 2026 (215 lowongan, termasuk kata kunci magang). Dari 4.043 baris mentah tersisa **474 lowongan** relevan dan unik (JobStreet 370, Indeed 104).",
    "**Kamus skill:** 115 skill (74 konsep, 41 tools) dalam 6 kategori: Stats/Math 25, ML/AI 24, Data Eng 20, MLOps/Cloud 17, Programming 16, BI/Viz 13, lengkap dengan alias bahasa Indonesia dan Inggris yang disusun dengan bantuan LLM lalu diperiksa manual.",
])
sim = E["simpul"]
table(c, ["Jenis simpul", "Jumlah", "Fitur simpul (dimensi)", "Keterangan"], [
    ["`Program_Studi`", sim["Program_Studi"], "embedding ID yang dilatih (64)", "satu simpul per prodi"],
    ["`Mata_Kuliah`", sim["Mata_Kuliah"], "embedding nama + deskripsi (384), semester (1), SKS (1), wajib/pilihan (2) = 388", "80 MK tanpa skill terdeteksi"],
    ["`Job_Role`", sim["Job_Role"], "embedding judul + deskripsi (384), klaster peran (5), jenjang (4) = 393", "DA 191, MLE 153, DS 52, DE 52, BI 26"],
    ["`Skill`", sim["Skill"], "embedding nama (384) + kategori one-hot (6) = 390", "varian ablasi: kategori saja, ID, deskripsi lapangan"],
    ["**Total**", f"**{fmt(sim['total'])}**", "", ""],
], [3.6, 1.8, 9.0, 6.0], "Jenis simpul dan fitur simpul EduBridge-KG")
b = E["busur_per_jenis"]
table(c, ["Jenis busur", "Arah", "Jumlah busur", "Sumber"], [
    ["`memiliki_mk`", "Program_Studi → Mata_Kuliah", fmt(b["program_studi/memiliki_mk/mata_kuliah"]), "kolom univ_id pada data MK"],
    ["`teaches_skill`", "Mata_Kuliah → Skill", fmt(b["mata_kuliah/teaches_skill/skill"]), "kamus skill pada nama MK (520) dan silabus (112); sasaran Tugas 1"],
    ["`requires_skill`", "Job_Role → Skill", fmt(b["job_role/requires_skill/skill"]), "kamus skill pada deskripsi lowongan (4.315 wajib, 561 nilai tambah); sasaran Tugas 2"],
    ["`co_occurs_with`", "Skill ↔ Skill", fmt(b["skill/co_occurs_with/skill"]), "1.360 pasangan skill yang muncul bersama di ≥ 5 lowongan dengan PMI > 0"],
    ["`prerequisite_of`", "Mata_Kuliah → Mata_Kuliah", fmt(b["mata_kuliah/prerequisite_of/mata_kuliah"]), "prasyarat parsial: UNS 18, UPN Jatim 15, ITERA 3"],
    ["busur balik `rev_*`", "kebalikan 4 jenis busur di atas", fmt(533 + 632 + 4876 + 36), "agar penerusan pesan berjalan dua arah"],
    ["**Total**", "9 jenis busur", f"**{fmt(E['total_busur_terarah'])}**", "busur terarah"],
], [3.6, 5.2, 2.4, 9.2], "Jenis busur EduBridge-KG")
para(c, f"Graf sangat jarang: hanya 1,03% pasangan MK × Skill yang memiliki busur `teaches_skill` (rata-rata {num(E['rata_skill_per_MK'], 2)} skill per MK), sedangkan pasangan Job × Skill terisi 8,95% (rata-rata {num(E['rata_skill_per_lowongan'], 2)} skill per lowongan).")
image(c, FIG / "ontologi_edubridge_kg.png", 15.5, "Ontologi EduBridge-KG: empat jenis simpul, lima jenis busur utama, dan busur sasaran tiga tugas prediksi")

c = clear(T[3].rows[2].cells[1])
image(c, FIG / "alur_penelitian.png", 20.0, "Alur penelitian EduBridge-KG")
items(c, [
    "**Akuisisi data.** Kurikulum diambil dari situs dan dokumen resmi 12 prodi. Halaman yang dilindungi pemeriksaan anti-bot tidak ditembus, tetapi disimpan manual lewat browser. Lowongan diambil dari Indeed dan JobStreet dengan jeda antar-permintaan; bila pemeriksaan anti-bot muncul, pengambilan dihentikan.",
    "**Wrangling.** MK umum, administratif, dan placeholder dibuang; SKS dan semester diseragamkan. Lowongan disaring berdasarkan relevansi judul, panjang deskripsi, lokasi, dan duplikat, lalu diberi klaster peran dan jenjang.",
    "**Ekstraksi skill.** Kamus 115 skill beserta aliasnya dicocokkan dengan regex pada nama MK, silabus, dan deskripsi lowongan untuk membentuk `teaches_skill` dan `requires_skill`. Pasangan skill yang sering muncul bersama di lowongan membentuk `co_occurs_with`.",
    "**Bangun graf.** Semua CSV disatukan menjadi `HeteroData` (PyTorch Geometric). Fitur teks dibuat sekali dengan sentence embedding multibahasa `paraphrase-multilingual-MiniLM-L12-v2` (384-d; Reimers & Gurevych, 2019, 2020) yang bobotnya dibekukan.",
    "**ENA dan EDA.** Struktur graf diperiksa: konektivitas, simpul terisolasi, sebaran derajat, betweenness centrality, heterofili lintas kategori, dan sparsity.",
    "**Validasi label.** 150 pasangan MK–Skill dinilai empat penilai. Dihitung kesepakatan (Cohen κ, PABAK, Gwet AC1, Fleiss κ) dan presisi label dengan selang kepercayaan Wilson. Temuan gold set dipakai untuk memperketat aturan ekstraksi dari silabus.",
    "**Pemodelan.** Lima model dibandingkan: HGT, R-GCN, GraphSAGE, MLP, dan XGBoost. HGT juga di-tuning pada 32 konfigurasi dengan memilih berdasarkan skor data validasi (HGT-tuned).",
    "**Evaluasi tiga tugas.** MK → Skill, Job → Skill, dan Job → Skill → MK (lowongan baru) dievaluasi dengan validasi silang 5 lipatan × beberapa seed. Selisih antarmodel diuji dengan uji Wilcoxon signed-rank berpasangan.",
    "**Interpretasi dan penerapan.** Kontribusi busur ditelusuri dengan oklusi busur, lalu hasil prediksi dirangkum menjadi peta skill-gap per prodi, kesenjangan makna skill kampus–lapangan, matriks kesiapan prodi × peran, dan simulasi counterfactual.",
])

c = clear(T[3].rows[3].cells[1])
para(c, "Wrangling dijalankan dengan skrip berurutan di folder `scripts/` (`consolidate_raw.py` → `clean_jobs.py` → `extract_skills.py` → `build_courses.py` → `finalize_csv.py` → `build_hetero.py`) sehingga seluruh dataset dapat dibangun ulang dari data mentah.", first=True)
heading(c, "a. Kurikulum")
items(c, [
    "Dari 789 baris MK mentah, 256 MK dibuang: 164 MK umum (agama, bahasa, kewarganegaraan), 48 MK administratif, tugas akhir, atau praktik kerja, dan 44 placeholder (misalnya \"Pilihan 1\"). Daftar dan alasannya disimpan di `courses_excluded.csv`.",
    "SKS dan semester diseragamkan menjadi angka; kategori diseragamkan menjadi Wajib/Pilihan. Prasyarat dicocokkan berdasarkan nama MK dengan kecocokan kabur ≥ 0,88, menghasilkan 36 busur `prerequisite_of`.",
    "Telkom University Bandung dan Surabaya memiliki 37 dari 39 nama MK yang sama. Karena itu evaluasi memakai validasi silang yang dikelompokkan per nama MK agar MK kembar tidak muncul di data latih dan data uji sekaligus.",
], numbered=False)
heading(c, "b. Lowongan")
table(c, ["Tahap penyaringan", "Baris dibuang", "Tersisa"], [
    ["Data mentah gabungan (1 dan 13 Des 2026)", "–", "4.043"],
    ["Lokasi di luar Indonesia", "79", "3.964"],
    ["Judul tidak relevan dengan lima klaster peran", "1.976", "1.988"],
    ["Deskripsi kurang dari 300 karakter", "173", "1.815"],
    ["Duplikat (URL sama, lalu judul + perusahaan + kota sama)", "1.341", "**474**"],
], [11.0, 3.5, 3.5], "Penyaringan data lowongan")
para(c, "Klaster peran diturunkan dari judul dengan aturan regex: Data Analyst (DA), Data Scientist (DS), Data Engineer (DE), Machine Learning Engineer (MLE, termasuk AI Engineer), dan Business Intelligence (BI). Jenjang (Intern, Junior, Mid, Senior) diturunkan dari judul atau deskripsi; bila tidak disebut, diisi Mid. Lowongan yang diunggah ulang di pengambilan kedua dihitung sekali.")
heading(c, "c. Ekstraksi skill")
para(c, "Setiap skill memiliki pola regex yang memuat alias bahasa Indonesia dan Inggris. Contoh potongan kamus (`scripts/taxonomy.py`):")
code(c, '''("Machine Learning", ML, r"machine learning|pembelajaran mesin|\\bml\\b", "konsep"),
("SQL",              P,  r"\\bsql\\b|mysql|postgre|t-sql|pl/sql",  "tool"),
("Power BI",         BI, r"power ?bi",                            "tool"),''')
para(c, "Bobot busur `teaches_skill` (`confidence_weight`) adalah 1,0 bila skill cocok di nama MK. Bila hanya muncul di silabus, skill harus disebut minimal 2 kali (bobot 0,6) atau 4 kali (bobot 0,8). Aturan minimal-sebutan ini ditambahkan setelah gold set menunjukkan bahwa satu sebutan di silabus terlalu longgar (presisi hanya 0,553). Hasilnya, busur turun dari 674 menjadi 632, dan presisi label silabus naik menjadi 0,806. Pada lowongan, skill di bawah judul seperti nice to have ditandai bukan wajib (`is_mandatory = 0`).")
para(c, "Busur `co_occurs_with` dibentuk dengan pointwise mutual information (PMI; Church & Hanks, 1990) dari lowongan:")
code(c, '''# n_s[a]: jumlah lowongan yang meminta skill a;  n_p[(a,b)]: jumlah lowongan yang meminta a dan b;  N: jumlah lowongan
co = [(a, b, c, math.log((c / N) / ((n_s[a] / N) * (n_s[b] / N))))
      for (a, b), c in n_p.items() if c >= MIN_COUNT]        # MIN_COUNT = 5
co = [x for x in co if x[3] > PMI_MIN]                         # PMI_MIN = 0''')
para(c, "Pada tugas Job → Skill, busur `co_occurs_with` dihitung ulang hanya dari busur data latih di setiap lipatan agar informasi data uji tidak bocor ke graf.")

c = clear(T[3].rows[4].cells[1])
para(c, "Exploratory Network Analysis (ENA) dijalankan dengan NetworkX pada dua tingkat (skrip `scripts/ena_laporan.py`, keluaran `outputs/ena_ringkasan.json`):", first=True)
items(c, [
    "**Graf utuh (tak berarah).** Semua simpul dan busur utama digabung untuk menghitung jumlah komponen terhubung, ukuran komponen terbesar, simpul terisolasi, MK tanpa busur `teaches_skill`, serta cakupan skill (muncul di MK, di lowongan, atau keduanya).",
    "**Sebaran derajat simpul Skill.** Derajat dihitung sebagai jumlah busur `teaches_skill` + `requires_skill` untuk melihat skill yang paling sering diajarkan dan diminta.",
    "**Jaringan `co_occurs_with`.** Pada subgraf antar-Skill dihitung kepadatan, komponen terbesar, dan betweenness centrality (Freeman, 1977) untuk menemukan skill yang menjadi jembatan antarkelompok skill.",
    "**Heterofili.** Proporsi pasangan `co_occurs_with` yang menghubungkan skill berbeda kategori, serta rata-rata jumlah kategori skill per lowongan dan per MK. Heterofili yang tinggi melemahkan agregasi rata-rata tetangga (Zhu dkk., 2020) dan menjadi salah satu alasan memilih model yang membedakan jenis simpul dan jenis busur.",
    "**Sparsity.** Proporsi pasangan MK × Skill dan Job × Skill yang tidak memiliki busur, sebagai dasar penentuan sampel negatif dan metrik evaluasi.",
])

# ====================== HASIL DAN PEMBAHASAN ======================
c = clear(T[4].rows[1].cells[1])
K = E["komponen"]; S = E["skill_cakupan"]; CO = E["co_occurs"]
para(c, f"**Konektivitas.** Graf utuh terdiri atas {fmt(sim['total'])} simpul dalam {K['jumlah']} komponen terhubung: satu komponen utama berisi {fmt(K['terbesar'])} simpul dan {K['simpul_terisolasi']} simpul terisolasi ({K['Job_Role_terisolasi']} lowongan yang tidak cocok dengan kamus skill dan simpul Skill *Julia*). Sebanyak {E['mk_tanpa_teaches_skill']} dari 533 MK (15,0%) tidak memiliki busur `teaches_skill`, tetapi tetap terhubung lewat `Program_Studi`. Dari 115 skill, {S['di_MK_dan_lowongan']} muncul di MK sekaligus lowongan, {S['hanya_lowongan']} hanya di lowongan, dan {S['hanya_MK']} hanya di MK. Artinya sepertiga skill yang diminta lowongan sama sekali tidak tertulis di kurikulum mana pun.", first=True)
t5 = E["top5_derajat_skill"]
para(c, "**Derajat simpul Skill** berpola long-tail. Lima skill dengan derajat tertinggi adalah " + ", ".join(f"{n} ({d1}: {m} MK, {j} lowongan)" for n, d1, m, j in t5) + ". Skill tools seperti SQL dan Python sangat sering diminta lowongan, tetapi hanya disebut di 5–6 nama MK; sebaliknya Statistika dan Analitik Data banyak muncul di keduanya.")
para(c, f"**Jaringan `co_occurs_with`** berisi {fmt(CO['pasangan'])} pasangan skill pada {CO['simpul_aktif']} simpul yang semuanya terhubung dalam satu komponen; {CO['skill_tanpa_pasangan']} skill tidak memiliki pasangan. Kepadatannya 0,347 di antara simpul aktif (0,207 terhadap seluruh 115 simpul Skill). Python, SQL, Kecerdasan Buatan, Machine Learning, dan Statistika memiliki betweenness centrality tertinggi, sehingga berperan sebagai jembatan antarkelompok skill (Gambar {CAP['Gambar'] + 1}).")
para(c, f"**Heterofili tinggi.** {num(CO['heterofili_lintas_kategori'] * 100, 1)}% pasangan `co_occurs_with` ({fmt(CO['pasangan_lintas_kategori'])} pasangan) menghubungkan skill berbeda kategori. Satu lowongan rata-rata meminta skill dari {num(E['rata_kategori_per_lowongan'], 2)} kategori, sedangkan satu MK yang memiliki busur hanya mencakup {num(E['rata_kategori_per_MK_berbusur'], 2)} kategori. Lowongan meminta kombinasi lintas kategori, sedangkan MK cenderung fokus pada satu kategori.")
image(c, FIG / "ena_network_centrality.png", 20.5, "Jaringan `co_occurs_with` antar-Skill (kiri) dan 10 simpul Skill dengan betweenness centrality tertinggi (kanan)")
image(c, FIG / "eda_graph_overview.png", 18.0, "Eksplorasi data: ketersediaan deskripsi MK per kampus, distribusi klaster peran, skill dengan derajat tertinggi, dan sebaran derajat")

c = clear(T[4].rows[2].cells[1])
heading(c, "a. Protokol pelatihan dan validasi")
items(c, [
    "**Pembagian data.** Validasi silang 5 lipatan terkelompok: busur `teaches_skill` dikelompokkan berdasarkan nama MK yang dinormalisasi (310 kelompok), sehingga MK kembar antar-kampus tidak bocor dari data latih ke data uji. Dari data latih, 10% kelompok disisihkan sebagai data validasi. Busur balik dari busur uji ikut disembunyikan.",
    "**Pelatihan.** Sampel negatif 1:1 diambil acak dari pasangan yang tidak berbusur. Busur latih dibagi acak setiap epoch: 30% sebagai busur supervisi dan 70% sebagai busur penerusan pesan (disjoint training), agar model tidak sekadar mengingat busur yang sedang diprediksi. Loss binary cross-entropy, optimizer AdamW (learning rate 1e-3, weight decay 1e-4), maksimal 200 epoch, penghentian dini dengan kesabaran 20 epoch berdasarkan skor data validasi.",
    "**Model.** Semua model graf memakai dekoder MLP yang sama atas `[h_u, h_v, h_u ⊙ h_v]`. HGT (Hu dkk., 2020) memakai proyeksi query/key/value per jenis simpul dan bobot atensi per jenis busur; R-GCN (Schlichtkrull dkk., 2018) membedakan jenis busur; GraphSAGE (Hamilton dkk., 2017) memperlakukan graf sebagai homogen. MLP memakai fitur simpul yang sama tanpa penerusan pesan, sehingga selisihnya dengan model graf murni berasal dari struktur graf. XGBoost (Chen & Guestrin, 2016) diberi fitur pasangan: fitur kedua simpul, perkalian elemen embedding, dan kemiripan kosinus.",
    "**Metrik.** PR-AUC sebagai metrik utama karena data sangat tidak seimbang, ditambah ROC-AUC, Hits@10, dan Mean Reciprocal Rank (MRR) yang difilter. Tugas lowongan baru memakai NDCG@10 (Järvelin & Kekäläinen, 2002). Selisih antarmodel diuji dengan uji Wilcoxon signed-rank berpasangan per (seed, lipatan) (Wilcoxon, 1945).",
    "**Perangkat.** Seluruh hasil di laporan ini dijalankan ulang dengan data final di GPU NVIDIA RTX 3050 6 GB (notebook 04 ±57 menit, notebook 05 ±72 menit).",
])
image(c, FIG / "training_curves.png", 18.0, "Kurva loss pelatihan dan skor data validasi per epoch (satu lipatan, seed 0)")

heading(c, "b. Tugas 1: MK → Skill")
mk = R05["tab_mk_skill"]
rows = [[m["model"], dec_str(m["pr_auc"]), dec_str(m["roc_auc"]), dec_str(m["hits10"]), dec_str(m["mrr"])] for m in mk]
rows[0][0] = "HGT bawaan (2 lapisan, tanpa residual)"; rows[1][0] = "HGT-tuned (2 lapisan, residual)"
rows[3][0] = "GraphSAGE"; rows[4][0] = "MLP (tanpa graf)"
table(c, ["Model", "PR-AUC", "ROC-AUC", "Hits@10", "MRR"], rows, [6.5, 3.2, 3.2, 3.2, 3.2],
      "Hasil Tugas 1 (MK → Skill), rata-rata ± simpangan baku dari 5 lipatan × 5 seed (25 kali pelatihan per model)", bold_rows=(1, 5))
g = pd.read_csv(OUT / "hgt_tuning_grid.csv").groupby(["layers", "residual"])[["val_pr_auc", "pr_auc"]].mean()
para(c, f"HGT bawaan justru terendah (PR-AUC 0,884). Untuk memberi perbandingan yang adil, HGT di-tuning pada 32 konfigurasi (1–2 lapisan, dimensi 64/128, dropout 0,2/0,5, dengan/tanpa koneksi residual, learning rate 1e-3/5e-3) pada 5 lipatan seed 0, dan konfigurasi dipilih berdasarkan skor **data validasi**, bukan data uji. Faktor penentu adalah koneksi residual. Tanpa residual, HGT 2 lapisan hanya mencapai PR-AUC data uji {num(g.loc[(2, False), 'pr_auc'])}, dan dengan residual naik menjadi {num(g.loc[(2, True), 'pr_auc'])}. Ini gejala over-smoothing (Li dkk., 2018): representasi simpul makin mirip setelah beberapa lapisan, dan koneksi residual (He dkk., 2016) mempertahankan informasi simpul itu sendiri. Konfigurasi terpilih: 2 lapisan, dimensi 128, 4 head, dropout 0,2, residual, learning rate 1e-3.")
para(c, "Setelah di-tuning, HGT naik 5,0 poin menjadi 0,934, setara dengan MLP (0,939; selisih tidak signifikan, p = 0,220), tetapi tetap di bawah XGBoost (0,967). Penyebab utamanya adalah cara label dibentuk: 520 dari 632 busur `teaches_skill` berasal dari kecocokan kamus pada nama MK, padahal fitur simpul MK juga memuat embedding nama MK. Model berbasis teks, khususnya XGBoost yang diberi kemiripan kosinus eksplisit, dapat mempelajari aturan pencocokan itu secara langsung.")
image(c, FIG / "benchmark.png", 18.0, "Perbandingan PR-AUC, ROC-AUC, Hits@10, dan MRR lima model pada Tugas 1")

heading(c, "c. Tugas 2: Job → Skill")
para(c, "Busur `requires_skill` disembunyikan dan diprediksi (5 lipatan × 3 seed). Fitur simpul lowongan **hanya berasal dari judul** (ditambah klaster dan jenjang), karena label diekstrak dari deskripsi lowongan; memakai deskripsi akan membocorkan jawaban. Dua pembanding sederhana ditambahkan: popularitas skill dan ko-okurensi skill.")
rows = [[m["model"], dec_str(m["pr_auc"]), dec_str(m["roc_auc"]), dec_str(m["hits10"]), dec_str(m["mrr"])] for m in R05["tab_job_skill"]]
table(c, ["Model", "PR-AUC", "ROC-AUC", "Hits@10", "MRR"], rows, [6.5, 3.2, 3.2, 3.2, 3.2],
      "Hasil Tugas 2 (Job → Skill), 5 lipatan × 3 seed", bold_rows=(0,))
para(c, "Pada tugas ini HGT-tuned menjadi model terbaik. Semua model jauh di atas popularitas dan ko-okurensi, yang menunjukkan bahwa kombinasi judul dan struktur graf mengandung informasi yang tidak dimiliki statistik sederhana.")

heading(c, "d. Tugas 3: Job → Skill → MK untuk lowongan baru")
para(c, "Lowongan uji tidak memiliki busur sama sekali (lowongan baru), hanya judulnya. Model memprediksi skill lowongan itu, lalu setiap MK diberi skor sebagai jumlah peluang skill yang diajarkan MK tersebut. Relevansi sebenarnya adalah jumlah skill yang benar-benar diminta lowongan dan diajarkan MK. Pembagian dikelompokkan per lowongan (5 lipatan × 3 seed).")
rows = [[m["model"], dec_str(m["skill_recall10"]), dec_str(m["skill_ndcg10"]), dec_str(m["mk_ndcg10"]), dec_str(m["pr_auc"])] for m in R05["tab_coldstart"]]
table(c, ["Model", "Skill Recall@10", "Skill NDCG@10", "MK NDCG@10", "PR-AUC skill"], rows, [5.0, 3.8, 3.8, 3.8, 3.8],
      "Hasil Tugas 3 (Job → Skill → MK untuk lowongan baru), 5 lipatan × 3 seed", bold_rows=(4,))
para(c, "Untuk lowongan yang benar-benar baru, XGBoost terbaik (MK NDCG@10 0,704) dan model graf setara dengan MLP. Lowongan baru belum memiliki tetangga di graf, sehingga penerusan pesan tidak bisa membawa informasi tambahan; semua model tetap jauh di atas popularitas (p < 0,001).")
image(c, FIG / "benchmark_job_skill_mk.png", 18.0, "Perbandingan model pada Tugas 2 (Job → Skill) dan Tugas 3 (Job → Skill → MK)")

heading(c, "e. Uji signifikansi")
sig = pd.read_csv(OUT / "uji_signifikansi_wilcoxon.csv")
rows = [[r.tugas, f"HGT-tuned vs {r.B}", dec_str(f"{r.selisih_rata_A_min_B:+.3f}"), r.A_menang, "< 0,001" if r.p_wilcoxon < 0.001 else num(r.p_wilcoxon)] for r in sig.itertuples()]
table(c, ["Tugas", "Perbandingan", "Selisih rata-rata", "HGT-tuned menang", "p (Wilcoxon)"], rows, [5.0, 5.4, 3.2, 3.4, 3.0],
      "Uji Wilcoxon signed-rank berpasangan per (seed, lipatan); selisih positif berarti HGT-tuned lebih baik", size=9)
para(c, "Pada Tugas 2, HGT-tuned unggul signifikan atas MLP (p = 0,004), R-GCN (p = 0,035), dan GraphSAGE (p = 0,048), dan unggul atas XGBoost di 80% pasangan dengan p = 0,055 (hampir signifikan). Pada Tugas 1 dan Tugas 3, XGBoost unggul signifikan.")

heading(c, "f. Ablasi fitur simpul Skill")
ab = pd.DataFrame(R05["ablasi_skill"])
order = ["kategori saja / keyword (6-d)", "ID terlatih (tanpa teks)", "nama + kategori (390-d, lama)", "nama + deskripsi industri + kategori"]
label = {"kategori saja / keyword (6-d)": "Kategori saja (6-d), skill sebagai keyword", "ID terlatih (tanpa teks)": "Embedding ID yang dilatih (tanpa teks)",
         "nama + kategori (390-d, lama)": "Embedding nama + kategori (390-d, dipakai)", "nama + deskripsi industri + kategori": "Embedding nama + deskripsi lapangan + kategori"}
rows = []
for v in order:
    h = ab[(ab.varian == v) & (ab.model == "HGT-tuned")].iloc[0]; m = ab[(ab.varian == v) & (ab.model == "MLP")].iloc[0]
    rows.append([label[v], dec_str(h.pr_auc), dec_str(m.pr_auc)])
table(c, ["Fitur simpul Skill", "HGT-tuned PR-AUC", "MLP PR-AUC"], rows, [9.5, 4.5, 4.5], "Ablasi fitur simpul Skill pada Tugas 1 (5 lipatan × 3 seed)", bold_rows=(2,))
al = {a["metode"]: a for a in R05["alias"]}
para(c, f"Embedding teks memberi kenaikan dibanding memperlakukan skill sebagai keyword: +2,8 poin untuk HGT-tuned dan +13 poin untuk MLP. Uji resolusi alias memperkuat hasil ini. Dari 366 alias di kamus (misalnya `mysql` → SQL, `typescript` → JavaScript), pencocokan kata tidak menemukan kecocokan apa pun untuk 71,6% alias (Hits@1 {num(al['Keyword (Jaccard token)']['Hits@1'])}), sedangkan embedding menemukan skill yang benar di lima teratas untuk {num(al['Embedding (kosinus)']['Hits@5'] * 100, 1)}% alias (Hits@1 {num(al['Embedding (kosinus)']['Hits@1'])}). Embedding juga belum sempurna, sehingga kamus alias tetap dipakai untuk membentuk busur dan embedding dipakai sebagai fitur simpul.")

heading(c, "g. Validasi ground truth (gold set)")
agr = pd.DataFrame(R05["gold_agreement"])
agr = agr[agr.pasangan.isin(["r1-r2", "r1-r3", "r2-r3", "r3-r4"])]
rows = [[f"Penilai {r.pasangan[1]} – {r.pasangan[4]}", r.n, f"{r.kesepakatan * 100:.1f}%".replace(".", ","), num(r.cohen_kappa), num(r.pabak), num(r.gwet_ac1)] for r in agr.itertuples()]
table(c, ["Pasangan penilai", "n", "Kesepakatan", "Cohen κ", "PABAK", "Gwet AC1"], rows, [5.0, 1.8, 3.0, 3.0, 3.0, 3.0], "Kesepakatan antarpenilai pada 150 pasangan MK–Skill", bold_rows=(0,))
pr = R05["gold_presisi"]
rows = [[("Nama MK" if p["sumber"] == "nama" else "Silabus") + (" (aturan lama, 150 sampel awal)" if p["cakupan"] == "150 sampel awal" else " (graf final)"), p["n"], p["ya"], num(p["presisi"]), dec_str(p["ci95_wilson"]).replace("[", "[").replace(", ", "; ")] for p in pr if not (p["sumber"] == "nama" and p["cakupan"] == "150 sampel awal")]
table(c, ["Sumber label", "Dinilai", "Benar", "Presisi", "CI 95% Wilson"], rows, [8.5, 2.2, 2.2, 2.4, 4.0], "Presisi label `teaches_skill` menurut suara mayoritas penilai")
para(c, "Label dari nama MK sangat tepat (0,980). Label dari silabus dengan aturan lama hanya 0,553; setelah aturan minimal-sebutan diterapkan, presisinya menjadi 0,806. Penilai 1 dan 2 mencapai κ = 0,679 (kesepakatan kuat). Nilai κ pasangan lain rendah walaupun kesepakatannya 80–83%, karena 80–88% jawaban adalah \"Ya\". Ketimpangan ini membuat κ turun tajam walau penilai jarang berbeda pendapat (paradoks κ; Feinstein & Cicchetti, 1990), sehingga dilaporkan pula PABAK (Byrt dkk., 1993) dan Gwet AC1 (Gwet, 2008) yang lebih tahan terhadap prevalence. Fleiss κ ketiga penilai pertama 0,398 (Fleiss, 1971). Label akhir memakai suara mayoritas.")
oo = pd.DataFrame(R05["oof_per_sumber"])
rows = []
for src, lab in [("nama", "Nama MK (520 busur)"), ("silabus", "Silabus saja (112 busur)")]:
    x = oo[oo.sumber == src].set_index("model")
    rows.append([lab, "semua ditemukan" if src == "nama" else "tidak ada yang ditemukan"] + [dec_str(x.loc[m, "roc_auc"]).split(" ±")[0] for m in ["HGT", "GraphSAGE", "MLP", "XGBoost"]])
table(c, ["Sumber label", "Aturan kamus (nama MK)", "HGT", "GraphSAGE", "MLP", "XGBoost"], rows, [4.6, 4.6, 2.5, 2.5, 2.5, 2.5],
      "ROC-AUC out-of-fold per sumber label: uji apakah model hanya meniru kamus")
para(c, "Pada busur yang skill-nya hanya tertulis di silabus, aturan kamus nama MK tidak menemukan satu pun, tetapi model tetap mencapai ROC-AUC 0,84–0,88. Model belajar dari kemiripan makna dan struktur graf, bukan sekadar meniru aturan pembentuk label. Membuang label yang ditolak penilai juga mengubah PR-AUC semua model paling banyak 0,001, sehingga hasil benchmark tidak sensitif terhadap kesalahan label.")
image(c, FIG / "gold_validation.png", 17.0, "Validasi gold set: presisi per sumber dan kategori skill, serta skor model pada label yang diterima dan ditolak penilai")

heading(c, "h. Uji per kampus (leave-one-campus-out)")
lo = pd.read_csv(OUT / "loco_runs.csv").pivot_table(index="kampus_uji", columns="model", values="pr_auc")
rows = [[k] + [num(lo.loc[k, m]) for m in ["HGT", "R-GCN", "GraphSAGE", "MLP", "XGBoost"]] for k in ["UNESA", "UPN", "Telkom Bandung"]]
table(c, ["Kampus uji", "HGT", "R-GCN", "GraphSAGE", "MLP", "XGBoost"], rows, [5.0, 2.7, 2.7, 2.7, 2.7, 2.7], "PR-AUC saat satu kampus disembunyikan seluruhnya dari data latih")
para(c, "Skor Telkom Bandung sangat tinggi (≥ 0,96) karena 36 nama MK-nya identik dengan Telkom Surabaya di data latih. Hal ini membenarkan keputusan memakai validasi silang yang dikelompokkan per nama MK pada evaluasi utama.")

# ====================== TEMUAN INSIGHT ======================
c = clear(T[5].rows[0].cells[1])
para(c, "**1. Nilai struktur graf bergantung pada seberapa informatif fitur teks.** Bila jawaban sudah tertulis di fitur simpul (label MK → Skill dibentuk dari nama MK), model berbasis teks seperti XGBoost paling kuat. Bila fitur teks lemah dan informasi tersebar di struktur graf (lowongan hanya diketahui judulnya; skill lain dan ko-okurensi harus dimanfaatkan), HGT-tuned menjadi model terbaik dan satu-satunya yang mengungguli MLP secara signifikan. Ini menjawab pertanyaan penelitian: HGT tidak selalu unggul, tetapi bermanfaat ketika sinyal relasional lebih kaya daripada sinyal teks.", first=True)
para(c, "**2. Koneksi residual menentukan kinerja HGT pada graf kecil.** Konfigurasi bawaan tanpa residual mengalami over-smoothing; menambahkan residual menaikkan PR-AUC sekitar 8 poin. Temuan ini praktis bagi penelitian lain yang memakai HGT pada graf pengetahuan berukuran kecil.")
para(c, "**3. Peran pekerjaan yang paling kurang disiapkan adalah Data Engineer dan ML Engineer.** Matriks kesiapan menghitung, untuk setiap prodi dan peran, rata-rata cakupan skill yang diminta lowongan peran tersebut, dibobot seberapa sering skill itu diminta. Tabel berikut memakai versi **tercatat** (hanya MK yang benar-benar menyebut skill tersebut):")
rd = pd.read_csv(OUT / "kesiapan_prodi_x_peran_tercatat.csv").set_index("univ_short")
rd = rd.loc[rd.mean(axis=1).sort_values(ascending=False).index]
rows = [[k] + [num(rd.loc[k, p], 2) for p in ["DA", "DS", "DE", "MLE", "BI"]] for k in rd.index]
table(c, ["Prodi", "DA", "DS", "DE", "MLE", "BI"], rows, [5.0, 2.6, 2.6, 2.6, 2.6, 2.6], "Kesiapan prodi × peran (versi tercatat; 0 = tidak ada skill yang diminta tercakup, 1 = semua tercakup)", size=9)
para(c, "Skill yang paling sering diminta tetapi jarang tertulis eksplisit di kurikulum adalah **Microsoft Excel** (diminta 63% lowongan Data Analyst), **Dashboard** (51%), **SQL** (45%), dan **Power BI** (38%). Pada peta skill-gap, kategori BI/Viz menjadi kesenjangan terbesar di **semua** 12 prodi. Angka kesiapan adalah batas bawah: tools seperti Excel dan SQL sering diajarkan di dalam MK lain tanpa disebut namanya.")
image(c, FIG / "kesiapan_prodi_x_peran.png", 17.0, "Matriks kesiapan prodi × peran pekerjaan (versi dengan prediksi model)")
para(c, "**4. Skill yang sama bisa bermakna berbeda di kampus dan di lapangan.** Untuk setiap skill dikumpulkan kalimat yang menyebutnya dari deskripsi lowongan (konteks lapangan) dan dari CPMK/silabus (konteks kampus), lalu dibandingkan dengan kemiripan kosinus embedding. Rata-rata kemiripannya 0,773. Kesenjangan makna terbesar:")
gp = pd.read_csv(OUT / "deskripsi_skill_industri_vs_kampus.csv").set_index("skill")
tafs = {"NLP": ("text mining dan analisis teks tak terstruktur", "LLM, fine-tuning, prompt engineering, aplikasi AI"),
        "Pengujian Hipotesis": ("uji hipotesis mean multivariat", "eksperimen dan A/B testing"),
        "Computer Vision": ("pengolahan citra dan sinyal (filtering, kompresi)", "image recognition, YOLO, OpenCV"),
        "Analisis Deret Waktu": ("metode dan model deret waktu", "forecasting pendapatan, biaya, dan perencanaan bisnis"),
        "Analisis Spasial": ("proses Poisson spasial dan peta", "geospatial analytics untuk segmentasi wilayah bisnis")}
rows = [[s, num(gp.loc[s, "kosinus_industri_vs_kampus"]), a, b] for s, (a, b) in tafs.items()]
table(c, ["Skill", "Kosinus", "Konteks kampus (CPMK/silabus)", "Konteks lapangan (lowongan)"], rows, [4.0, 2.0, 7.2, 7.2], "Skill dengan kesenjangan makna terbesar antara kampus dan lapangan", size=9)
para(c, "Hasil ini menjawab pertanyaan siapa yang mendeskripsikan skill: identitas skill ditetapkan oleh kamus, kampus mendeskripsikannya melalui CPMK/silabus, dan lapangan melalui deskripsi lowongan. Kedua deskripsi itu berbeda untuk skill tertentu, dan perbedaan itu dapat menjadi masukan langsung untuk revisi CPMK, misalnya menambahkan konteks penerapan LLM pada MK NLP atau A/B testing pada MK statistika inferensial.")
para(c, "**5. Penjelasan prediksi dapat ditelusuri.** Oklusi busur (menghapus satu busur lalu mengukur turunnya skor) menunjukkan bahwa prediksi \"MK Deep Learning mengajarkan Machine Learning\" terutama bersandar pada busur `teaches_skill` MK itu ke skill Deep Learning, lalu pada MK lain yang mengajarkan Machine Learning. Pola ini masuk akal secara domain. GNNExplainer (Ying dkk., 2019) bawaan PyTorch Geometric belum mendukung lapisan HGT, sehingga oklusi busur dipakai sebagai pengganti.")
cf = pd.read_csv(OUT / "counterfactual_uplift.csv")
para(c, "**6. Simulasi counterfactual.** Penambahan busur `teaches_skill` untuk tiga skill prioritas (MLOps, Generative AI/LLM, Airflow) pada UNESA, UNAIR, dan ITS mengubah skor kecocokan total prodi sebesar " +
     ", ".join(f"{r.prodi} " + re.sub(r"(\d), (-?\d)", r"\1; \2", dec_str(r.kenaikan_total_pct)).replace(" [", "% [") for r in cf.itertuples()) +
     ". Hanya ITS yang naik dengan selang kepercayaan di atas nol. Efeknya kecil dan tidak selalu positif, sehingga hasil ini diperlakukan sebagai respons model, bukan klaim kausal bahwa perubahan kurikulum akan memberi dampak yang sama.")
para(c, "**Manfaat data mining dari model GNN.** (a) Prodi mendapat daftar MK kandidat untuk setiap lowongan baru hanya dari judulnya; (b) prodi dapat melihat peran pekerjaan yang paling kurang disiapkan dan skill yang perlu ditegaskan di CPMK; (c) skor model membantu menemukan label yang salah: label yang ditolak penilai mendapat skor XGBoost rata-rata 0,386, sedangkan label yang diterima 0,754.")

# ====================== KESIMPULAN DAN SARAN ======================
c = clear(T[6].rows[1].cells[1])
items(c, [
    "**Dataset dan graf.** EduBridge-KG berhasil menghubungkan 533 MK dari 12 prodi S1 Sains Data dengan 474 lowongan Data/AI Indonesia melalui 115 simpul Skill, dalam graf berisi 1.134 simpul dan 14.874 busur terarah. Dataset, kode, dan seluruh hasil dapat dibangun ulang dari repositori.",
    "**Ground truth sudah divalidasi.** Label `teaches_skill` adalah silver standard yang dibentuk otomatis, dengan presisi 0,980 untuk label dari nama MK dan 0,806 untuk label dari silabus. Model tidak sekadar meniru kamus, dan hasil benchmark tidak sensitif terhadap label yang salah.",
    "**Jawaban pertanyaan penelitian.** HGT bawaan tidak unggul. Setelah di-tuning dengan adil (kuncinya koneksi residual), HGT menjadi model graf terbaik di Tugas 1 dan model terbaik di Tugas 2 (Job → Skill, PR-AUC 0,912), satu-satunya yang mengungguli MLP secara signifikan. Pada Tugas 1 dan lowongan baru, XGBoost tetap unggul karena fitur teks sudah memuat jawabannya.",
    "**Kontribusi bagi prodi.** Alur Job → Skill → MK menghasilkan matriks kesiapan prodi × peran. Data Engineer dan ML Engineer adalah peran yang paling kurang disiapkan, dan skill tools BI (Excel, Dashboard, SQL, Power BI) adalah kesenjangan terbesar. Perbedaan makna skill antara kampus dan lapangan (misalnya NLP dan Pengujian Hipotesis) dapat menjadi masukan revisi CPMK.",
    "**Temuan untuk masyarakat.** Calon mahasiswa dan mahasiswa dapat memakai peta kesiapan untuk melihat skill yang perlu dipelajari di luar kurikulum sesuai peran yang diminati, terutama tools BI dan data engineering yang banyak diminta lowongan tetapi jarang tertulis di kurikulum.",
])

c = clear(T[6].rows[2].cells[1])
items(c, [
    "**Perbesar dan perbarui data lowongan.** 474 lowongan masih di bawah target 500–800. Pengambilan berkala (misalnya bulanan) memungkinkan analisis tren yang belum bisa dilakukan dengan dua pengambilan berjarak 12 hari.",
    "**Kumpulkan silabus dan CPMK.** Baru 76 dari 533 MK memiliki silabus. Bekerja sama dengan prodi untuk memperoleh CPMK akan mengurangi ketergantungan label pada nama MK, yang merupakan penyebab utama keunggulan model teks.",
    "**Validasi label `requires_skill`** dengan gold set seperti pada `teaches_skill`, serta perbesar gold set label silabus (saat ini 31 busur).",
    "**Kurangi sirkularitas label** dengan memakai deskripsi skill dari lapangan atau CPMK sebagai fitur dan memisahkan teks pembentuk label dari teks fitur, atau dengan label dari pakar.",
    "**Uji model graf untuk lowongan baru** dengan menghubungkan lowongan baru ke graf lewat kemiripan judul (misalnya busur ke lowongan serupa), sehingga penerusan pesan dapat dimanfaatkan sejak awal.",
    "**Konfirmasi matriks kesiapan dengan prodi**, karena matriks mengukur skill yang tertulis, bukan yang benar-benar diajarkan.",
])

# ====================== DAFTAR PUSTAKA ======================
REF = [
    "Aljohani, N. R., Aslam, A., Khadidos, A. O., & Hassan, S.-U. (2022). Bridging the skill gap between the acquired university curriculum and the requirements of the job market: A data-driven analysis of scientific literature. _{Journal of Innovation & Knowledge, 7}_(3), 100190. https://doi.org/10.1016/j.jik.2022.100190",
    "Byrt, T., Bishop, J., & Carlin, J. B. (1993). Bias, prevalence and kappa. _{Journal of Clinical Epidemiology, 46}_(5), 423–429. https://doi.org/10.1016/0895-4356(93)90018-V",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. _{Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining}_, 785–794. https://doi.org/10.1145/2939672.2939785",
    "Church, K. W., & Hanks, P. (1990). Word association norms, mutual information, and lexicography. _{Computational Linguistics, 16}_(1), 22–29.",
    "Feinstein, A. R., & Cicchetti, D. V. (1990). High agreement but low kappa: I. The problems of two paradoxes. _{Journal of Clinical Epidemiology, 43}_(6), 543–549. https://doi.org/10.1016/0895-4356(90)90158-L",
    "Fettach, Y., Ghogho, M., & Benatallah, B. (2022). Knowledge graphs in education and employability: A survey on applications and techniques. _{IEEE Access, 10}_. https://doi.org/10.1109/ACCESS.2022.3194063",
    "Fey, M., & Lenssen, J. E. (2019). Fast graph representation learning with PyTorch Geometric. _{ICLR Workshop on Representation Learning on Graphs and Manifolds}_.",
    "Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. _{Psychological Bulletin, 76}_(5), 378–382. https://doi.org/10.1037/h0031619",
    "Freeman, L. C. (1977). A set of measures of centrality based on betweenness. _{Sociometry, 40}_(1), 35–41. https://doi.org/10.2307/3033543",
    "Gwet, K. L. (2008). Computing inter-rater reliability and its variance in the presence of high agreement. _{British Journal of Mathematical and Statistical Psychology, 61}_(1), 29–48. https://doi.org/10.1348/000711006X126600",
    "Hamilton, W. L., Ying, R., & Leskovec, J. (2017). Inductive representation learning on large graphs. _{Advances in Neural Information Processing Systems, 30}_, 1024–1034.",
    "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. _{Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition}_, 770–778. https://doi.org/10.1109/CVPR.2016.90",
    "Hu, Z., Dong, Y., Wang, K., & Sun, Y. (2020). Heterogeneous graph transformer. _{Proceedings of The Web Conference 2020}_, 2704–2710. https://doi.org/10.1145/3366423.3380027",
    "Indeed Hiring Lab. (2025, 27 Februari). _{AI at work: The rise of the GenAI consultant}_. https://www.hiringlab.org/2025/02/27/ai-at-work-rise-of-the-genai-consultant/",
    "Järvelin, K., & Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. _{ACM Transactions on Information Systems, 20}_(4), 422–446. https://doi.org/10.1145/582415.582418",
    "Ji, S., Pan, S., Cambria, E., Marttinen, P., & Yu, P. S. (2022). A survey on knowledge graphs: Representation, acquisition, and applications. _{IEEE Transactions on Neural Networks and Learning Systems, 33}_(2), 494–514. https://doi.org/10.1109/TNNLS.2021.3070843",
    "Li, Q., Han, Z., & Wu, X.-M. (2018). Deeper insights into graph convolutional networks for semi-supervised learning. _{Proceedings of the AAAI Conference on Artificial Intelligence, 32}_(1), 3538–3545. https://doi.org/10.1609/aaai.v32i1.11604",
    "Lightcast. (2025). _{The generative AI job market: 2025 data insights}_. https://lightcast.io/resources/blog/the-generative-ai-job-market-2025-data-insights",
    "Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. _{Proceedings of EMNLP-IJCNLP 2019}_, 3982–3992. https://doi.org/10.18653/v1/D19-1410",
    "Reimers, N., & Gurevych, I. (2020). Making monolingual sentence embeddings multilingual using knowledge distillation. _{Proceedings of EMNLP 2020}_, 4512–4525. https://doi.org/10.18653/v1/2020.emnlp-main.365",
    "Schlichtkrull, M., Kipf, T. N., Bloem, P., van den Berg, R., Titov, I., & Welling, M. (2018). Modeling relational data with graph convolutional networks. _{The Semantic Web: ESWC 2018}_, 593–607. https://doi.org/10.1007/978-3-319-93417-4_38",
    "Wilcoxon, F. (1945). Individual comparisons by ranking methods. _{Biometrics Bulletin, 1}_(6), 80–83. https://doi.org/10.2307/3001968",
    "World Economic Forum. (2025). _{The future of jobs report 2025}_. https://www.weforum.org/publications/the-future-of-jobs-report-2025/",
    "Wu, Z., Pan, S., Chen, F., Long, G., Zhang, C., & Yu, P. S. (2021). A comprehensive survey on graph neural networks. _{IEEE Transactions on Neural Networks and Learning Systems, 32}_(1), 4–24. https://doi.org/10.1109/TNNLS.2020.2978386",
    "Ying, R., Bourgeois, D., You, J., Zitnik, M., & Leskovec, J. (2019). GNNExplainer: Generating explanations for graph neural networks. _{Advances in Neural Information Processing Systems, 32}_.",
    "Zhou, J., Cui, G., Hu, S., Zhang, Z., Yang, C., Liu, Z., Wang, L., Li, C., & Sun, M. (2020). Graph neural networks: A review of methods and applications. _{AI Open, 1}_, 57–81. https://doi.org/10.1016/j.aiopen.2021.01.001",
    "Zhu, J., Yan, Y., Zhao, L., Heimann, M., Akoglu, L., & Koutra, D. (2020). Beyond homophily in graph neural networks: Current limitations and effective designs. _{Advances in Neural Information Processing Systems, 33}_, 7793–7804.",
]
c = clear(T[7].rows[1].cells[1])
for i, r in enumerate(REF):
    p = para(c, r, align="left", indent=(1.0, -1.0), space_after=3, first=(i == 0), auto_italic=False)
cp = d.core_properties; cp.author = cp.last_modified_by = "Muhammad Naza Firmansyah"; cp.title = "Laporan Akhir EduBridge-KG"
d.save(DST); print("tersimpan:", DST, "| gambar:", CAP["Gambar"], "| tabel:", CAP["Tabel"])
