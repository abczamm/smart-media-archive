from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass
class DriveFileMetadata:
    file_id: str
    name: str
    folder: str
    uploaded_at: str
    web_view_link: str


def build_dummy_drive_link(file_id: str) -> str:
    return f"https://drive.google.com/file/d/{file_id}/view"


def normalize_drive_rows(rows: Iterable[dict[str, object]]) -> list[dict[str, object]]:
    normalized = []
    for row in rows:
        normalized.append(
            {
                "nama_file": row.get("name", ""),
                "folder": row.get("folder", ""),
                "tanggal_upload": row.get("uploaded_at", ""),
                "link_drive": row.get("web_view_link", ""),
            }
        )
    return normalized

