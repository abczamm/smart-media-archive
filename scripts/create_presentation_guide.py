from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
OUTPUT_DOCX = REPORTS_DIR / "panduan_presentasi_smartarchive_ai.docx"
OUTPUT_MD = REPORTS_DIR / "panduan_presentasi_smartarchive_ai.md"


TITLE = "SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(10)


def add_table(document: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.width = Inches(widths[index])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "E8EEF5")
        set_cell_text(cell, header, bold=True)

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].width = Inches(widths[index])
            cells[index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_text(cells[index], value)

    document.add_paragraph()


def add_bullets(document: Document, items: list[str]) -> None:
    for item in items:
        document.add_paragraph(item, style="List Bullet")


def add_numbered(document: Document, items: list[str]) -> None:
    for item in items:
        document.add_paragraph(item, style="List Number")


def configure_styles(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for style_name, size, color in [
        ("Heading 1", 16, "2E74B5"),
        ("Heading 2", 13, "2E74B5"),
        ("Heading 3", 12, "1F4D78"),
    ]:
        style = document.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.bold = True


def add_title_page(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(TITLE)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor.from_string("0B2545")

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Panduan Presentasi dan Naskah Penjelasan Project")
    run.font.name = "Calibri"
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor.from_string("555555")

    document.add_paragraph()
    add_table(
        document,
        ["Bagian", "Isi"],
        [
            ["Nama", "........................................................"],
            ["Mata Kuliah", "Pengantar Kecerdasan Buatan"],
            ["Topik", "Chatbot pencarian foto dan dokumen berbasis Decision Tree pada Google Drive"],
            ["Teknologi", "Python, Streamlit, Scikit-Learn, Pandas, SQLite, Google Drive API"],
        ],
        [1.8, 4.7],
    )


def build_markdown_text() -> str:
    return f"""# {TITLE}

## Ringkasan Presentasi

Project ini adalah sistem arsip digital berbasis AI yang membantu pengguna mencari foto dan dokumen melalui chatbot. Data file disimpan dan diambil dari Google Drive, metadata disimpan ke CSV dan SQLite, lalu kategori arsip diklasifikasikan dengan algoritma Decision Tree dari Scikit-Learn.

Kalimat pembuka presentasi:
Selamat pagi/siang. Pada kesempatan ini saya akan mempresentasikan project SmartArchive AI, yaitu sistem pencarian arsip foto dan dokumen berbasis Decision Tree dengan antarmuka chatbot. Project ini dibuat untuk menunjukkan penerapan Artificial Intelligence sederhana dalam pengelolaan arsip digital.

## Latar Belakang Masalah

Dalam pengelolaan arsip digital, file sering tersebar di banyak folder dan sulit ditemukan kembali. Pengguna biasanya harus mengingat nama file atau membuka folder satu per satu. Masalah ini menjadi lebih rumit jika arsip terdiri dari foto kegiatan, proposal, surat, sertifikat, dan laporan dari beberapa tahun.

SmartArchive AI dibuat untuk menjawab masalah tersebut dengan cara:

- Mengelola metadata arsip secara terstruktur.
- Mengklasifikasikan file berdasarkan kategori.
- Menyediakan pencarian dengan bahasa alami.
- Menampilkan hasil pencarian beserta link Google Drive.
- Menyediakan dashboard agar data mudah dianalisis.

## Tujuan Project

- Menerapkan algoritma Decision Tree pada kasus klasifikasi arsip digital.
- Membuat chatbot sederhana untuk pencarian foto dan dokumen.
- Menghubungkan metadata arsip dengan Google Drive.
- Menyimpan data dalam CSV dan SQLite.
- Menampilkan statistik arsip melalui dashboard Streamlit.

## Dataset

Dataset minimal mengikuti ketentuan tugas, yaitu 50 data foto dan 50 data dokumen. Data yang digunakan berisi metadata file, bukan isi file secara penuh.

Kolom dataset:

- id
- nama_file
- jenis
- kategori
- tahun
- folder
- tanggal_upload
- link_drive
- keyword

Kategori foto:

- Wisuda
- Olahraga
- Keagamaan
- Seminar
- Organisasi

Kategori dokumen:

- Proposal
- Surat
- Sertifikat
- Laporan

## Alur Sistem

1. File arsip berada di Google Drive.
2. Sistem melakukan sinkronisasi metadata file menggunakan Google Drive API.
3. Metadata disimpan ke CSV dan SQLite.
4. Dataset digunakan untuk melatih model Decision Tree.
5. Pengguna mengetik pertanyaan di chatbot.
6. Chatbot mengambil kata kunci, jenis file, kategori, dan tahun.
7. Sistem mencari file yang cocok di database.
8. Hasil ditampilkan dalam bentuk nama file, kategori, tahun, folder, dan link Google Drive.

## Penjelasan Decision Tree

Decision Tree adalah algoritma klasifikasi yang bekerja seperti pohon keputusan. Model membagi data berdasarkan fitur tertentu sampai menghasilkan prediksi kategori.

Dalam project ini, fitur yang digunakan antara lain:

- Nama file
- Jenis file
- Tahun
- Keyword

Output model adalah kategori arsip, misalnya Wisuda, Proposal, Sertifikat, atau Laporan.

Kalimat presentasi:
Saya menggunakan DecisionTreeClassifier dari Scikit-Learn karena algoritma ini mudah dijelaskan untuk project akademik. Bentuknya menyerupai pohon keputusan, sehingga cocok untuk menunjukkan bagaimana sistem mengambil keputusan berdasarkan fitur metadata file.

## Penjelasan Chatbot

Chatbot pada project ini bukan chatbot generatif, melainkan chatbot pencarian berbasis aturan sederhana. Chatbot membaca query pengguna dan mencari informasi penting.

Contoh query:

- Cari foto wisuda
- Cari proposal ramadhan
- Cari sertifikat juara
- Cari laporan tahun 2026
- Cari foto seminar

Yang dilakukan chatbot:

- Mengambil keyword dari query.
- Mengenali jenis file, misalnya foto atau dokumen.
- Mengenali kategori, misalnya wisuda atau laporan.
- Mengenali tahun jika disebutkan.
- Mencari data yang cocok di database.

Jika tidak ada data yang cocok, sistem menampilkan:

File tidak ditemukan. Silakan gunakan kata kunci lain.

## Penjelasan Google Drive

Google Drive digunakan sebagai tempat penyimpanan file arsip. Sistem mengambil metadata dari Drive, seperti nama file, folder, tanggal upload, dan link file. Dengan cara ini, aplikasi tidak perlu menyimpan file asli di dalam project, tetapi cukup menyimpan metadata dan tautan ke file.

Catatan penting:

- Google Drive API digunakan untuk membaca metadata.
- OAuth digunakan saat perlu mengupload file demo ke folder Drive.
- SQLite tetap digunakan sebagai database lokal agar aplikasi cepat dan bisa berjalan saat demo.

## Penjelasan SQLite

SQLite digunakan sebagai database lokal. Tabel utama bernama files. Data dari Google Drive disinkronkan ke SQLite agar dashboard, chatbot, dan model AI membaca sumber data yang sama.

Alasan memakai SQLite:

- Ringan dan tidak perlu server database.
- Cocok untuk project akademik.
- Mudah dipresentasikan.
- Bisa dikembangkan ke MySQL atau PostgreSQL jika project diperbesar.

## Penjelasan Dashboard

Dashboard dibuat dengan Streamlit. Fungsi dashboard adalah menampilkan gambaran umum data arsip.

Fitur dashboard:

- Total file arsip.
- Jumlah foto.
- Jumlah dokumen.
- Statistik kategori.
- Distribusi tahun.
- Preview data arsip.
- Halaman chatbot.
- Halaman model AI.
- Halaman sinkronisasi Google Drive.

## Skenario Demo

Urutan demo yang disarankan:

1. Jalankan aplikasi dengan run_app.bat.
2. Tunjukkan dashboard dan jumlah data.
3. Buka halaman Dataset untuk memperlihatkan metadata file.
4. Buka halaman Model AI untuk memperlihatkan akurasi dan contoh prediksi.
5. Buka halaman Chatbot.
6. Coba query: Cari foto wisuda.
7. Coba query: Cari proposal ramadhan.
8. Coba query: Cari laporan tahun 2026.
9. Klik link Google Drive pada hasil pencarian.
10. Jelaskan bahwa data berasal dari Google Drive dan disimpan ke SQLite.

## Kelebihan Project

- Menggunakan algoritma AI nyata, yaitu DecisionTreeClassifier.
- Memiliki chatbot pencarian bahasa alami.
- Terhubung dengan Google Drive.
- Data tersimpan dalam CSV dan SQLite.
- Dashboard mudah dipahami.
- Struktur kode modular dan bisa dikembangkan.

## Keterbatasan Project

- Chatbot masih berbasis keyword sederhana.
- Klasifikasi sangat bergantung pada nama file dan keyword.
- Belum menggunakan OCR untuk membaca isi dokumen.
- Belum menggunakan semantic search.
- Belum ada sistem login multi-user.

## Pengembangan Selanjutnya

- Menambahkan OCR untuk membaca isi PDF atau gambar.
- Menggunakan semantic search agar pencarian lebih fleksibel.
- Menambahkan autentikasi pengguna.
- Menghubungkan metadata dengan Google Sheets.
- Membuat fitur upload langsung dari dashboard.
- Mengembangkan sistem menjadi aplikasi multi-user.

## Contoh Pertanyaan Dosen dan Jawaban

Pertanyaan: Mengapa menggunakan Decision Tree?
Jawaban: Karena Decision Tree mudah dipahami, cocok untuk klasifikasi sederhana, dan dapat menjelaskan proses pengambilan keputusan berdasarkan fitur metadata seperti nama file, jenis, tahun, dan keyword.

Pertanyaan: Apakah chatbot ini memakai AI generatif?
Jawaban: Tidak. Chatbot ini adalah chatbot pencarian berbasis natural language sederhana. AI utama pada project ini ada pada klasifikasi kategori menggunakan DecisionTreeClassifier.

Pertanyaan: Apa peran Google Drive?
Jawaban: Google Drive digunakan sebagai penyimpanan file asli. Aplikasi mengambil metadata dan link file dari Google Drive, lalu metadata tersebut digunakan untuk pencarian dan klasifikasi.

Pertanyaan: Mengapa masih memakai SQLite?
Jawaban: SQLite digunakan sebagai database lokal agar aplikasi ringan, cepat, dan mudah dijalankan untuk demo. Untuk pengembangan lebih besar, database bisa diganti ke MySQL atau PostgreSQL.

Pertanyaan: Bagaimana jika file tidak ditemukan?
Jawaban: Sistem akan menampilkan pesan bahwa file tidak ditemukan dan pengguna diminta memakai kata kunci lain.

## Penutup Presentasi

Kesimpulannya, SmartArchive AI menunjukkan penerapan Artificial Intelligence sederhana pada pengelolaan arsip digital. Sistem ini menggabungkan Decision Tree, chatbot, Google Drive, SQLite, dan dashboard Streamlit sehingga pengguna dapat mencari arsip foto maupun dokumen dengan lebih cepat dan mudah.
"""


def build_docx() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    document = Document()
    configure_styles(document)
    add_title_page(document)

    sections: list[tuple[str, list[str] | str]] = [
        (
            "Ringkasan Presentasi",
            "Project ini adalah sistem arsip digital berbasis AI yang membantu pengguna mencari foto dan dokumen melalui chatbot. Data file disimpan dan diambil dari Google Drive, metadata disimpan ke CSV dan SQLite, lalu kategori arsip diklasifikasikan dengan algoritma Decision Tree dari Scikit-Learn.",
        ),
        (
            "Kalimat Pembuka",
            "Selamat pagi/siang. Pada kesempatan ini saya akan mempresentasikan project SmartArchive AI, yaitu sistem pencarian arsip foto dan dokumen berbasis Decision Tree dengan antarmuka chatbot. Project ini dibuat untuk menunjukkan penerapan Artificial Intelligence sederhana dalam pengelolaan arsip digital.",
        ),
        (
            "Latar Belakang Masalah",
            "Dalam pengelolaan arsip digital, file sering tersebar di banyak folder dan sulit ditemukan kembali. Pengguna biasanya harus mengingat nama file atau membuka folder satu per satu. SmartArchive AI membantu pencarian arsip dengan metadata, klasifikasi, chatbot, dashboard, dan tautan Google Drive.",
        ),
    ]

    for heading, body in sections:
        document.add_heading(heading, level=1)
        document.add_paragraph(body)

    document.add_heading("Tujuan Project", level=1)
    add_bullets(
        document,
        [
            "Menerapkan algoritma Decision Tree pada kasus klasifikasi arsip digital.",
            "Membuat chatbot sederhana untuk pencarian foto dan dokumen.",
            "Menghubungkan metadata arsip dengan Google Drive.",
            "Menyimpan data dalam CSV dan SQLite.",
            "Menampilkan statistik arsip melalui dashboard Streamlit.",
        ],
    )

    document.add_heading("Dataset dan Kategori", level=1)
    document.add_paragraph("Dataset mengikuti ketentuan tugas, yaitu minimal 50 data foto dan 50 data dokumen. Data yang digunakan berupa metadata file, bukan isi file secara penuh.")
    add_table(
        document,
        ["Jenis", "Kategori"],
        [
            ["Foto", "Wisuda, Olahraga, Keagamaan, Seminar, Organisasi"],
            ["Dokumen", "Proposal, Surat, Sertifikat, Laporan"],
        ],
        [1.5, 5.0],
    )
    add_table(
        document,
        ["Kolom Dataset", "Keterangan"],
        [
            ["nama_file", "Nama file pada Google Drive"],
            ["jenis", "Foto atau Dokumen"],
            ["kategori", "Label kategori hasil klasifikasi"],
            ["tahun", "Tahun arsip"],
            ["folder", "Lokasi folder Google Drive"],
            ["tanggal_upload", "Tanggal file diunggah"],
            ["link_drive", "Tautan file Google Drive"],
            ["keyword", "Kata kunci untuk pencarian dan klasifikasi"],
        ],
        [1.8, 4.7],
    )

    document.add_heading("Alur Sistem", level=1)
    add_numbered(
        document,
        [
            "File arsip berada di Google Drive.",
            "Sistem melakukan sinkronisasi metadata file menggunakan Google Drive API.",
            "Metadata disimpan ke CSV dan SQLite.",
            "Dataset digunakan untuk melatih model Decision Tree.",
            "Pengguna mengetik pertanyaan di chatbot.",
            "Chatbot mengambil kata kunci, jenis file, kategori, dan tahun.",
            "Sistem mencari file yang cocok di database.",
            "Hasil ditampilkan dalam bentuk nama file, kategori, tahun, folder, dan link Google Drive.",
        ],
    )

    document.add_heading("Penjelasan Decision Tree", level=1)
    document.add_paragraph("Decision Tree adalah algoritma klasifikasi yang bekerja seperti pohon keputusan. Model membagi data berdasarkan fitur tertentu sampai menghasilkan prediksi kategori.")
    add_bullets(document, ["Input fitur: nama file, jenis file, tahun, dan keyword.", "Output model: kategori arsip, seperti Wisuda, Proposal, Sertifikat, atau Laporan.", "Library yang digunakan: Scikit-Learn dengan DecisionTreeClassifier."])
    document.add_paragraph("Kalimat presentasi: Saya menggunakan DecisionTreeClassifier karena algoritma ini mudah dijelaskan untuk project akademik. Bentuknya menyerupai pohon keputusan, sehingga cocok untuk menunjukkan bagaimana sistem mengambil keputusan berdasarkan fitur metadata file.")

    document.add_heading("Penjelasan Chatbot", level=1)
    document.add_paragraph("Chatbot pada project ini bukan chatbot generatif, melainkan chatbot pencarian berbasis aturan sederhana. Chatbot membaca query pengguna dan mencari informasi penting.")
    add_table(
        document,
        ["Contoh Query", "Makna yang Dideteksi"],
        [
            ["Cari foto wisuda", "Jenis Foto, kategori Wisuda"],
            ["Cari proposal ramadhan", "Jenis Dokumen, kategori Proposal, keyword Ramadhan"],
            ["Cari sertifikat juara", "Jenis Dokumen, kategori Sertifikat, keyword Juara"],
            ["Cari laporan tahun 2026", "Jenis Dokumen, kategori Laporan, tahun 2026"],
        ],
        [2.4, 4.1],
    )

    document.add_heading("Penjelasan Google Drive dan SQLite", level=1)
    document.add_paragraph("Google Drive digunakan sebagai tempat penyimpanan file arsip. Sistem mengambil metadata seperti nama file, folder, tanggal upload, dan link file. SQLite digunakan sebagai database lokal agar dashboard, chatbot, dan model AI membaca sumber data yang sama.")

    document.add_heading("Penjelasan Dashboard", level=1)
    add_bullets(
        document,
        [
            "Dashboard menampilkan total file, jumlah foto, jumlah dokumen, statistik kategori, dan distribusi tahun.",
            "Halaman Dataset menampilkan metadata file dan filter data.",
            "Halaman Chatbot digunakan untuk mencari arsip dengan bahasa alami.",
            "Halaman Model AI menampilkan akurasi, contoh prediksi, dan fitur penting model.",
            "Halaman Google Drive digunakan untuk sinkronisasi data asli dari folder Drive.",
        ],
    )

    document.add_heading("Skenario Demo", level=1)
    add_numbered(
        document,
        [
            "Jalankan aplikasi dengan run_app.bat.",
            "Tunjukkan dashboard dan jumlah data.",
            "Buka halaman Dataset untuk memperlihatkan metadata file.",
            "Buka halaman Model AI untuk memperlihatkan akurasi dan contoh prediksi.",
            "Buka halaman Chatbot.",
            "Coba query: Cari foto wisuda.",
            "Coba query: Cari proposal ramadhan.",
            "Coba query: Cari laporan tahun 2026.",
            "Klik link Google Drive pada hasil pencarian.",
            "Jelaskan bahwa data berasal dari Google Drive dan disimpan ke SQLite.",
        ],
    )

    document.add_heading("Kelebihan dan Keterbatasan", level=1)
    add_table(
        document,
        ["Kelebihan", "Keterbatasan"],
        [
            ["Menggunakan algoritma AI nyata, yaitu DecisionTreeClassifier.", "Chatbot masih berbasis keyword sederhana."],
            ["Terhubung dengan Google Drive dan SQLite.", "Klasifikasi bergantung pada nama file dan keyword."],
            ["Dashboard mudah dipahami saat demo.", "Belum ada OCR, semantic search, dan login multi-user."],
        ],
        [3.25, 3.25],
    )

    document.add_heading("Pengembangan Selanjutnya", level=1)
    add_bullets(
        document,
        [
            "Menambahkan OCR untuk membaca isi PDF atau gambar.",
            "Menggunakan semantic search agar pencarian lebih fleksibel.",
            "Menambahkan autentikasi pengguna.",
            "Menghubungkan metadata dengan Google Sheets.",
            "Membuat fitur upload langsung dari dashboard.",
        ],
    )

    document.add_heading("Contoh Pertanyaan Dosen dan Jawaban", level=1)
    add_table(
        document,
        ["Pertanyaan", "Jawaban Singkat"],
        [
            ["Mengapa menggunakan Decision Tree?", "Karena mudah dipahami, cocok untuk klasifikasi sederhana, dan dapat menjelaskan keputusan berdasarkan fitur metadata."],
            ["Apakah chatbot memakai AI generatif?", "Tidak. Chatbot ini berbasis pencarian keyword. AI utama ada pada klasifikasi Decision Tree."],
            ["Apa peran Google Drive?", "Google Drive menjadi penyimpanan file asli, sedangkan aplikasi mengambil metadata dan link file."],
            ["Mengapa memakai SQLite?", "SQLite ringan, mudah dijalankan, dan cocok untuk demo akademik tanpa server database tambahan."],
            ["Bagaimana jika file tidak ditemukan?", "Sistem menampilkan pesan bahwa file tidak ditemukan dan pengguna diminta memakai kata kunci lain."],
        ],
        [2.35, 4.15],
    )

    document.add_heading("Penutup Presentasi", level=1)
    document.add_paragraph("Kesimpulannya, SmartArchive AI menunjukkan penerapan Artificial Intelligence sederhana pada pengelolaan arsip digital. Sistem ini menggabungkan Decision Tree, chatbot, Google Drive, SQLite, dan dashboard Streamlit sehingga pengguna dapat mencari arsip foto maupun dokumen dengan lebih cepat dan mudah.")

    document.save(OUTPUT_DOCX)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_MD.write_text(build_markdown_text(), encoding="utf-8")
    build_docx()
    print(OUTPUT_DOCX)
    print(OUTPUT_MD)


if __name__ == "__main__":
    main()

