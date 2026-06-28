from __future__ import annotations

import os

from smart_archive.drive_sync import sync_google_drive
from smart_archive.drive_settings import load_drive_settings


settings = load_drive_settings()
FOLDER_ID = os.getenv("SMARTARCHIVE_DRIVE_FOLDER_ID", settings.folder_link)
FOLDER_NAME = os.getenv("SMARTARCHIVE_DRIVE_FOLDER_NAME", settings.folder_name)

dataframe = sync_google_drive(
    folder_id=FOLDER_ID,
    folder_name=FOLDER_NAME,
)
print(dataframe.head())
