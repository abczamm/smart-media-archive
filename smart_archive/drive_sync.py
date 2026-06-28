from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build

from .config import CSV_PATH, DB_PATH, MODEL_PATH
from .database import initialize_database
from .drive_settings import save_drive_settings
from .model import save_artifact, train_model


BASE_DIR = Path(__file__).resolve().parent.parent
SERVICE_ACCOUNT_FILE = BASE_DIR / "credentials" / "service_account.json"
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
FOLDER_MIME_TYPE = "application/vnd.google-apps.folder"

REQUIRED_COLUMNS = [
    "id",
    "nama_file",
    "jenis",
    "kategori",
    "tahun",
    "folder",
    "tanggal_upload",
    "link_drive",
    "keyword",
]


def extract_folder_id(folder_input: str) -> str:
    value = folder_input.strip()
    if not value:
        raise ValueError("Folder ID atau link Google Drive masih kosong.")

    patterns = [
        r"/folders/([a-zA-Z0-9_-]+)",
        r"[?&]id=([a-zA-Z0-9_-]+)",
        r"^([a-zA-Z0-9_-]{20,})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, value)
        if match:
            return match.group(1)
    raise ValueError("Format folder Google Drive tidak dikenali. Gunakan link folder atau folder ID.")


def get_drive_service():
    if not SERVICE_ACCOUNT_FILE.exists():
        raise FileNotFoundError(
            f"Credential tidak ditemukan: {SERVICE_ACCOUNT_FILE}. "
            "Simpan service account JSON di folder credentials."
        )

    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES,
    )
    return build("drive", "v3", credentials=credentials)


def detect_jenis(mime_type: str, file_name: str) -> str:
    file_name_lower = file_name.lower()
    if "image" in mime_type or file_name_lower.endswith((".jpg", ".jpeg", ".png", ".webp")):
        return "Foto"
    return "Dokumen"


def detect_kategori(file_name: str, jenis: str) -> str:
    name = file_name.lower()
    photo_rules = [
        ("Wisuda", ["wisuda", "kelulusan", "toga", "graduation"]),
        ("Olahraga", ["olahraga", "voli", "futsal", "basket", "lomba", "turnamen"]),
        ("Keagamaan", ["agama", "keagamaan", "ramadhan", "pengajian", "idulfitri", "shalat"]),
        ("Seminar", ["seminar", "workshop", "pelatihan", "narasumber"]),
        ("Organisasi", ["organisasi", "rapat", "himpunan", "pengurus", "kepanitiaan"]),
    ]
    document_rules = [
        ("Proposal", ["proposal", "pengajuan", "rencana"]),
        ("Surat", ["surat", "undangan", "pemberitahuan"]),
        ("Sertifikat", ["sertifikat", "piagam", "juara", "penghargaan"]),
        ("Laporan", ["laporan", "lpj", "evaluasi", "rekap"]),
    ]

    category_rules = photo_rules if jenis == "Foto" else document_rules + photo_rules
    for category, keywords in category_rules:
        if any(keyword in name for keyword in keywords):
            return category
    return "Organisasi" if jenis == "Foto" else "Laporan"


def detect_tahun(file_name: str, uploaded_at: str) -> int:
    match = re.search(r"(?<!\d)(20\d{2})(?!\d)", file_name)
    if match:
        return int(match.group(1))
    match = re.search(r"(?<!\d)(20\d{2})(?!\d)", uploaded_at)
    if match:
        return int(match.group(1))
    return 2026


def make_keyword(file_name: str, kategori: str, jenis: str, folder: str) -> str:
    clean_name = re.sub(r"[_\-.]+", " ", file_name.lower())
    clean_folder = re.sub(r"[/_\\.-]+", " ", folder.lower())
    tokens = f"{clean_name} {clean_folder} {kategori.lower()} {jenis.lower()}"
    return " ".join(tokens.split())


def list_drive_files(folder_id: str, folder_name: str = "Google Drive") -> list[dict[str, Any]]:
    service = get_drive_service()
    all_files: list[dict[str, Any]] = []

    def fetch_children(parent_id: str, current_folder: str) -> None:
        page_token = None
        while True:
            response = service.files().list(
                q=f"'{parent_id}' in parents and trashed=false",
                spaces="drive",
                fields=(
                    "nextPageToken, "
                    "files(id, name, mimeType, createdTime, modifiedTime, webViewLink)"
                ),
                pageToken=page_token,
                supportsAllDrives=True,
                includeItemsFromAllDrives=True,
            ).execute()

            for file in response.get("files", []):
                file_path = f"{current_folder}/{file.get('name', '')}".strip("/")
                if file.get("mimeType") == FOLDER_MIME_TYPE:
                    fetch_children(file["id"], file_path)
                else:
                    file["folder"] = current_folder
                    all_files.append(file)

            page_token = response.get("nextPageToken")
            if not page_token:
                break

    fetch_children(folder_id, folder_name)
    return all_files


def convert_drive_to_dataset(files: list[dict[str, Any]], folder_name: str = "Google Drive") -> pd.DataFrame:
    records: list[dict[str, object]] = []
    for index, file in enumerate(files, start=1):
        nama_file = str(file.get("name", ""))
        mime_type = str(file.get("mimeType", ""))
        tanggal_upload = str(file.get("createdTime") or file.get("modifiedTime") or "")
        folder = str(file.get("folder") or folder_name)
        link_drive = str(file.get("webViewLink", ""))
        jenis = detect_jenis(mime_type, nama_file)
        kategori = detect_kategori(nama_file, jenis)
        tahun = detect_tahun(nama_file, tanggal_upload)

        records.append(
            {
                "id": index,
                "nama_file": nama_file,
                "jenis": jenis,
                "kategori": kategori,
                "tahun": tahun,
                "folder": folder,
                "tanggal_upload": tanggal_upload[:10],
                "link_drive": link_drive,
                "keyword": make_keyword(nama_file, kategori, jenis, folder),
            }
        )

    dataframe = pd.DataFrame(records, columns=REQUIRED_COLUMNS)
    return dataframe


def save_synced_data(dataframe: pd.DataFrame) -> None:
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(CSV_PATH, index=False, encoding="utf-8")
    initialize_database(DB_PATH, dataframe)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("DROP TABLE IF EXISTS arsip")
        connection.commit()
    artifact = train_model(dataframe)
    save_artifact(artifact, MODEL_PATH)


def sync_google_drive(folder_id: str, folder_name: str = "Google Drive") -> pd.DataFrame:
    resolved_folder_id = extract_folder_id(folder_id)
    print("Mengambil data dari Google Drive...")
    files = list_drive_files(resolved_folder_id, folder_name=folder_name)
    print(f"Jumlah file ditemukan: {len(files)}")

    dataframe = convert_drive_to_dataset(files, folder_name=folder_name)
    if dataframe.empty:
        raise ValueError("Folder Google Drive tidak memiliki file yang dapat disinkronkan.")

    print("Menyimpan CSV, SQLite, dan model...")
    save_synced_data(dataframe)
    save_drive_settings(folder_id, folder_name)
    print("Sinkronisasi selesai.")
    return dataframe
