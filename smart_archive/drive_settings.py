from __future__ import annotations

import json
from dataclasses import dataclass

from .config import DEFAULT_DRIVE_FOLDER_LINK, DEFAULT_DRIVE_FOLDER_NAME, DRIVE_SETTINGS_PATH


@dataclass(frozen=True)
class DriveSettings:
    folder_link: str
    folder_name: str


def load_drive_settings() -> DriveSettings:
    if not DRIVE_SETTINGS_PATH.exists():
        return DriveSettings(DEFAULT_DRIVE_FOLDER_LINK, DEFAULT_DRIVE_FOLDER_NAME)

    try:
        data = json.loads(DRIVE_SETTINGS_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return DriveSettings(DEFAULT_DRIVE_FOLDER_LINK, DEFAULT_DRIVE_FOLDER_NAME)

    return DriveSettings(
        folder_link=str(data.get("folder_link") or DEFAULT_DRIVE_FOLDER_LINK),
        folder_name=str(data.get("folder_name") or DEFAULT_DRIVE_FOLDER_NAME),
    )


def save_drive_settings(folder_link: str, folder_name: str) -> DriveSettings:
    DRIVE_SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    settings = DriveSettings(folder_link=folder_link.strip(), folder_name=folder_name.strip())
    DRIVE_SETTINGS_PATH.write_text(
        json.dumps(settings.__dict__, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return settings
