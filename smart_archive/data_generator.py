from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from itertools import cycle
from pathlib import Path

import pandas as pd

from .config import (
    DOCUMENT_CATEGORIES,
    DOCUMENT_EXTENSIONS,
    DOCUMENT_KEYWORDS,
    PHOTO_CATEGORIES,
    PHOTO_EXTENSIONS,
    PHOTO_KEYWORDS,
    RANDOM_SEED,
)


@dataclass(frozen=True)
class ArchiveTemplate:
    category: str
    keywords: list[str]
    extensions: list[str]
    jenis: str


def _build_templates() -> list[ArchiveTemplate]:
    templates: list[ArchiveTemplate] = []
    for category in PHOTO_CATEGORIES:
        templates.append(ArchiveTemplate(category, PHOTO_KEYWORDS[category], PHOTO_EXTENSIONS, "Foto"))
    for category in DOCUMENT_CATEGORIES:
        templates.append(ArchiveTemplate(category, DOCUMENT_KEYWORDS[category], DOCUMENT_EXTENSIONS, "Dokumen"))
    return templates


def _compose_file_name(category: str, keywords: list[str], year: int, index: int, extension: str) -> str:
    stem = f"{category}_{keywords[index % len(keywords)]}_{year}_{index + 1:02d}"
    return f"{stem}{extension}"


def _build_record(template: ArchiveTemplate, year: int, index: int, extension: str) -> dict[str, object]:
    file_name = _compose_file_name(template.category, template.keywords, year, index, extension)
    folder = f"GoogleDrive/{template.jenis}/{template.category}/{year}"
    upload_date = date(year, ((index % 12) + 1), ((index * 3) % 27) + 1)
    keyword = ", ".join(
        {
            template.category.lower(),
            *template.keywords,
            template.jenis.lower(),
            str(year),
        }
    )
    drive_id = f"{template.category[:3].lower()}{year}{index + 1:02d}"
    return {
        "nama_file": file_name,
        "jenis": template.jenis,
        "kategori": template.category,
        "tahun": year,
        "folder": folder,
        "tanggal_upload": upload_date.isoformat(),
        "link_drive": f"https://drive.google.com/file/d/{drive_id}/view",
        "keyword": keyword,
    }


def generate_dataset() -> pd.DataFrame:
    records: list[dict[str, object]] = []
    year_cycle = cycle([2023, 2024, 2025, 2026])

    for template in _build_templates():
        total_records = 10 if template.jenis == "Foto" else 13
        for index in range(total_records):
            year = next(year_cycle)
            extension = template.extensions[index % len(template.extensions)]
            records.append(_build_record(template, year, index, extension))

    dataframe = pd.DataFrame(records)
    dataframe.insert(0, "id", range(1, len(dataframe) + 1))
    return dataframe[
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


def save_dataset(dataframe: pd.DataFrame, csv_path: Path) -> Path:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(csv_path, index=False, encoding="utf-8")
    return csv_path

