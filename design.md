# SmartArchive AI Design

## 1. System Overview

SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot is a web-based archive search system for academic AI demonstration. The system focuses on:

- Decision Tree classification
- Natural language chatbot search
- Google Drive based archive access
- Metadata management with SQLite and optional Google Sheets sync
- Dashboard analytics for photo and document archives

The design follows the assignment theme:

`Chatbot Pencarian Foto dan Dokumen Berbasis Decision Tree pada Google Drive`

## 2. Business Flow

1. User types a natural language query.
2. Chatbot extracts keywords, file type, category, and year.
3. System classifies the archive category using `DecisionTreeClassifier`.
4. System searches metadata in SQLite or synced Google Sheets data.
5. Matching records are returned with Google Drive links.
6. Dashboard updates archive statistics and search summaries.

## 3. High-Level Architecture

User
-> Web Interface
-> Chatbot Engine
-> Text Preprocessing
-> Intent and Entity Detection
-> Decision Tree Classifier
-> Metadata Search Layer
-> Result Formatter
-> Result Display

The web interface can be implemented in Python/Streamlit for fast prototyping, while the architecture stays flexible enough for a PHP front end if the project is extended later.

## 4. Main Modules

### 4.1 Dashboard Module

Purpose:

- Show archive statistics
- Display photo and document totals
- Show category distribution
- Show year distribution
- Preview recent dataset records

### 4.2 Dataset Module

Purpose:

- Store and manage archive metadata
- Support CSV import and export
- Keep a consistent structure for training and search

Required fields:

- File name
- File type
- Category
- Year
- Folder
- Upload date
- Drive link
- Keywords

### 4.3 Decision Tree Module

Purpose:

- Train the AI classifier
- Predict archive categories from metadata
- Support academic explanation of the model

Training flow:

Dataset
-> Feature preparation
-> Text and metadata encoding
-> Decision Tree training
-> Evaluation
-> Model saving

Saved model example:

- `models/trained_model.pkl`

### 4.4 Chatbot Module

Purpose:

- Process natural language search
- Recognize archive intent
- Return relevant file records

Example workflow:

User Query
-> Preprocessing
-> Keyword Detection
-> File Type Detection
-> Category Detection
-> Year Detection
-> Database Search
-> Response Generation

Example input:

`Cari foto wisuda tahun 2026`

Example output:

- `Wisuda2026.jpg`
- Category: Wisuda
- Year: 2026
- Drive Link: Google Drive URL

### 4.5 Google Drive Sync Module

Purpose:

- Read file metadata from Google Drive
- Store file name, folder, upload date, and link
- Support future live synchronization

If API credentials are unavailable during development, the system can use dummy metadata and simulated Drive links for presentation.

### 4.6 Google Sheets Metadata Module

Purpose:

- Act as an optional external metadata index
- Support collaboration and review workflows
- Mirror the same records used in SQLite

This module is optional in the first version, but the architecture should keep it easy to add later.

## 5. Database Design

Primary local database:

- SQLite

Database name:

- `archive.db`

Main table:

- `files`

Recommended schema:

| Field | Type |
| --- | --- |
| id | INTEGER |
| nama_file | TEXT |
| jenis | TEXT |
| kategori | TEXT |
| tahun | INTEGER |
| folder | TEXT |
| tanggal_upload | DATE |
| link_drive | TEXT |
| keyword | TEXT |

## 6. Dataset Design

Minimum dataset size:

- 50 photo records
- 50 document records
- 100 records total minimum

Expected file formats:

- CSV for dataset exchange
- SQLite for runtime storage

Example records:

| Nama File | Jenis | Kategori | Tahun |
| --- | --- | --- | --- |
| Wisuda2026.jpg | Foto | Wisuda | 2026 |
| VoliPutri.jpg | Foto | Olahraga | 2026 |
| ProposalRamadhan.doc | Dokumen | Proposal | 2026 |
| SertifikatJuara.pdf | Dokumen | Sertifikat | 2025 |

## 7. AI Design Notes

The classification model should:

- Use `DecisionTreeClassifier`
- Be trained from dataset records
- Use file name, file type, year, and keywords as input features
- Predict the most likely category
- Show accuracy and sample predictions in the UI

For presentation purposes, the model should also include a short explanation of why a sample record was classified into a specific category.

## 8. Search Design Notes

The search module should:

- Tokenize and clean user queries
- Detect file type terms such as `foto`, `dokumen`, `pdf`, `word`, and `excel`
- Detect category words such as `wisuda`, `proposal`, `sertifikat`, and `laporan`
- Detect year patterns like `2025` or `2026`
- Query local metadata and return matched records

Fallback response:

`File tidak ditemukan. Silakan gunakan kata kunci lain.`

## 9. User Interface Design

### Sidebar Menu

- Dashboard
- Chatbot
- Dataset
- Model AI
- About

### Dashboard Page

- Total file cards
- Photo and document counters
- Category chart
- Year chart
- Recent dataset preview

### Chatbot Page

- Chat input
- Search button
- Search history
- Result cards

### Dataset Page

- View data table
- Filter by type
- Filter by category
- Filter by year
- Export CSV

### Model AI Page

- Model accuracy
- Training data count
- Sample predictions
- Decision tree summary

## 10. Technology Stack

Recommended stack for the prototype:

- Python
- Scikit-Learn
- Pandas
- Streamlit
- SQLite
- Google Drive API

Optional future extension:

- Google Sheets API
- PHP web interface
- Authentication system
- Multi-user support
- OCR search
- Semantic search

## 11. Non-Functional Requirements

- Search response should feel fast for classroom demos
- The project should be easy to explain
- The codebase should stay modular and maintainable
- The architecture should make Google Drive and Google Sheets integration easy to add later

## 12. Deliverables

The final package should include:

- Source code
- Dataset CSV
- SQLite database
- Trained model file
- Dashboard application
- Chatbot search module
- README documentation
- Academic report
- Demo video
