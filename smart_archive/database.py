from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY,
    nama_file TEXT NOT NULL,
    jenis TEXT NOT NULL,
    kategori TEXT NOT NULL,
    tahun INTEGER NOT NULL,
    folder TEXT NOT NULL,
    tanggal_upload TEXT NOT NULL,
    link_drive TEXT NOT NULL,
    keyword TEXT NOT NULL
)
"""


def get_connection(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def initialize_database(db_path: Path, dataframe: pd.DataFrame) -> Path:
    prepared = dataframe.copy()
    if "id" not in prepared.columns:
        prepared.insert(0, "id", range(1, len(prepared) + 1))
    prepared = prepared[
        [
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
    ]

    with get_connection(db_path) as connection:
        connection.execute(SCHEMA)
        connection.execute("DELETE FROM files")
        prepared.to_sql("files", connection, if_exists="append", index=False)
        connection.commit()
    return db_path


def load_dataframe(db_path: Path) -> pd.DataFrame:
    with get_connection(db_path) as connection:
        return pd.read_sql_query("SELECT * FROM files ORDER BY id", connection)


def has_data(db_path: Path) -> bool:
    if not db_path.exists():
        return False
    try:
        with get_connection(db_path) as connection:
            row = connection.execute("SELECT COUNT(*) FROM files").fetchone()
            return bool(row and row[0] > 0)
    except sqlite3.Error:
        return False


def get_stats(db_path: Path) -> dict[str, object]:
    dataframe = load_dataframe(db_path)
    return {
        "total_files": len(dataframe),
        "total_photos": int((dataframe["jenis"] == "Foto").sum()),
        "total_documents": int((dataframe["jenis"] == "Dokumen").sum()),
        "category_counts": dataframe["kategori"].value_counts().to_dict(),
        "year_counts": dataframe["tahun"].value_counts().sort_index().to_dict(),
    }
