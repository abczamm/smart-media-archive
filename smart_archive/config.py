from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATABASE_DIR = BASE_DIR / "database"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"

CSV_PATH = DATA_DIR / "dataset_arsip.csv"
DB_PATH = DATABASE_DIR / "archive.db"
MODEL_PATH = MODELS_DIR / "trained_model.pkl"
DRIVE_SETTINGS_PATH = DATA_DIR / "drive_settings.json"

APP_NAME = "SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot"
DEFAULT_TOP_RESULTS = 10
DEFAULT_DRIVE_FOLDER_LINK = "https://drive.google.com/drive/folders/16K6lpLuNAzkjyY8Ks-daCJarglmww534?usp=drive_link"
DEFAULT_DRIVE_FOLDER_NAME = "Arsip Google Drive"
RANDOM_SEED = 42

PHOTO_CATEGORIES = ["Wisuda", "Olahraga", "Keagamaan", "Seminar", "Organisasi"]
DOCUMENT_CATEGORIES = ["Proposal", "Surat", "Sertifikat", "Laporan"]
ALL_CATEGORIES = PHOTO_CATEGORIES + DOCUMENT_CATEGORIES

PHOTO_KEYWORDS = {
    "Wisuda": ["wisuda", "kelulusan", "toga", "alumni", "graduation"],
    "Olahraga": ["olahraga", "voli", "futsal", "basket", "turnamen"],
    "Keagamaan": ["keagamaan", "ramadhan", "pengajian", "shalat", "idulfitri"],
    "Seminar": ["seminar", "workshop", "kuliah", "narasumber", "presentasi"],
    "Organisasi": ["organisasi", "rapat", "pengurus", "himpunan", "kepanitiaan"],
}

DOCUMENT_KEYWORDS = {
    "Proposal": ["proposal", "ramadhan", "pengajuan", "rencana", "kegiatan", "program"],
    "Surat": ["surat", "undangan", "pemberitahuan", "resmi", "administrasi"],
    "Sertifikat": ["sertifikat", "penghargaan", "juara", "prestasi", "kompetisi"],
    "Laporan": ["laporan", "evaluasi", "pertanggungjawaban", "realisasi", "rekap"],
}

PHOTO_EXTENSIONS = [".jpg", ".jpeg", ".png"]
DOCUMENT_EXTENSIONS = [".pdf", ".docx", ".xlsx"]

STOPWORDS = {
    "cari",
    "tolong",
    "lihat",
    "kan",
    "saya",
    "yang",
    "untuk",
    "dengan",
    "dan",
    "ke",
    "di",
    "tahun",
    "file",
    "data",
    "arsip",
}

TYPE_PHOTO_TOKENS = {"foto", "poto", "photo", "gambar", "image", "img", "jpeg", "jpg", "png", "webp"}
TYPE_DOCUMENT_TOKENS = {"dokumen", "document", "pdf", "word", "doc", "docx", "excel", "xlsx", "surat", "proposal", "sertifikat", "laporan"}

CATEGORY_TOKEN_MAP = {
    "wisuda": "Wisuda",
    "lulus": "Wisuda",
    "kelulusan": "Wisuda",
    "toga": "Wisuda",
    "olahraga": "Olahraga",
    "voli": "Olahraga",
    "futsal": "Olahraga",
    "basket": "Olahraga",
    "keagamaan": "Keagamaan",
    "ramadhan": "Keagamaan",
    "pengajian": "Keagamaan",
    "seminar": "Seminar",
    "workshop": "Seminar",
    "organisasi": "Organisasi",
    "rapat": "Organisasi",
    "proposal": "Proposal",
    "surat": "Surat",
    "sertifikat": "Sertifikat",
    "juara": "Sertifikat",
    "laporan": "Laporan",
    "evaluasi": "Laporan",
}
