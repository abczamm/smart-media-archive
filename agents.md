# SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot

## Project Goal

Build a simple academic AI system for digital archive search that combines:

- Decision Tree classification
- Natural language chatbot search
- Google Drive based file storage
- Google Sheets or SQLite metadata indexing
- Web dashboard analytics

The project theme must stay aligned with the assignment title:

`Chatbot Pencarian Foto dan Dokumen Berbasis Decision Tree pada Google Drive`

## Assignment Alignment

The final project should support the assignment requirements listed in the PDF:

- Search photo archives and document archives using natural language
- Handle file types such as photo, PDF, Word, and Excel
- Use `DecisionTreeClassifier` from Scikit-Learn
- Read metadata such as file name, file link, folder, and upload date
- Show matching results with Google Drive links
- Provide a dashboard for archive statistics and search results
- Include a dataset with at least 50 photo records and 50 document records
- Deliver source code, dataset, dashboard, video demo, and project report

## Required Categories

Photo categories:

- Wisuda
- Olahraga
- Keagamaan
- Seminar
- Organisasi

Document categories:

- Proposal
- Surat
- Sertifikat
- Laporan

## Data and Storage

Current project storage should use SQLite for the local prototype:

- Database name: `archive.db`
- Main table: `files`
- Required columns: `id`, `nama_file`, `jenis`, `kategori`, `tahun`, `folder`, `tanggal_upload`, `link_drive`, `keyword`

The architecture must still allow future Google Drive and Google Sheets integration:

- Google Drive for file storage
- Google Sheets for metadata indexing
- SQLite for local development and offline demos

## AI Requirements

Implement a real classification flow with Scikit-Learn:

- Use `DecisionTreeClassifier`
- Train from dataset records
- Use input features such as file name, file type, year, and keywords
- Output predicted category
- Display accuracy, sample predictions, and a short explanation of the classification result

## Chatbot Requirements

The chatbot should:

- Extract keywords from user queries
- Detect file type
- Detect category
- Detect year if mentioned
- Search the metadata store
- Return relevant file records

Example queries:

- Cari foto wisuda
- Cari proposal ramadhan
- Cari sertifikat juara
- Cari laporan tahun 2026
- Cari foto seminar

If no result is found, return:

`File tidak ditemukan. Silakan gunakan kata kunci lain.`

## Technical Direction

The implementation can use Python for the current prototype, and the design should stay modular so it can later be adapted to PHP if needed for the web layer.

Recommended structure:

- Presentation layer for dashboard and chatbot UI
- Service layer for search, classification, and metadata sync
- Data layer for CSV and SQLite handling
- Integration layer for Google Drive and Google Sheets

## Quality Rules

Follow these principles:

- Clean architecture
- Modular programming
- Separation of concerns
- Reusable functions
- Readable naming
- Type hints where practical

Avoid:

- Hardcoded values
- Monolithic files
- Duplicate logic
- Unclear variable names

## Deliverables

The project package should contain:

- Source code
- Dataset CSV
- SQLite database
- Trained Decision Tree model
- Streamlit or equivalent web dashboard
- Chatbot search module
- `README.md`
- Academic report
- Demo video
