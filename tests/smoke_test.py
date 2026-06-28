from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import pandas as pd

from smart_archive.bootstrap import ensure_project_assets
from smart_archive.chatbot import search_archives
from smart_archive.config import CSV_PATH, DB_PATH, MODEL_PATH
from smart_archive.database import load_dataframe
from smart_archive.model import load_artifact


def main() -> None:
    ensure_project_assets()

    assert CSV_PATH.exists(), "Dataset CSV belum terbentuk."
    assert DB_PATH.exists(), "Database SQLite belum terbentuk."
    assert MODEL_PATH.exists(), "Model Decision Tree belum terbentuk."

    csv_dataframe = pd.read_csv(CSV_PATH)
    db_dataframe = load_dataframe(DB_PATH)
    artifact = load_artifact(MODEL_PATH)

    assert len(csv_dataframe) >= 1, "Dataset harus memiliki minimal 1 record."
    assert {"Foto", "Dokumen"} & set(csv_dataframe["jenis"]), "Kolom jenis harus berisi Foto atau Dokumen."
    assert len(db_dataframe) == len(csv_dataframe), "Jumlah data SQLite tidak sama dengan CSV."
    assert artifact["accuracy"] >= 0.70, "Akurasi model terlalu rendah untuk demo akademik."

    first_record = csv_dataframe.iloc[0]
    queries = [
        f"Cari {str(first_record['kategori']).lower()}",
        f"Cari tahun {int(first_record['tahun'])}",
    ]
    for query in queries:
        result = search_archives(csv_dataframe, query)
        assert result.records, f"Query tidak menghasilkan data: {query}"

    print("Smoke test sukses. Dataset, database, model, dan chatbot berjalan.")


if __name__ == "__main__":
    main()
