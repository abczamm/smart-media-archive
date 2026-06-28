from __future__ import annotations

import os
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from googleapiclient.errors import HttpError
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from PIL import Image, ImageDraw, ImageFont

from smart_archive.drive_sync import extract_folder_id, sync_google_drive


BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "generated_drive_assets"
SERVICE_ACCOUNT_FILE = BASE_DIR / "credentials" / "service_account.json"
OAUTH_CLIENT_FILE = BASE_DIR / "credentials" / "oauth_client.json"
OAUTH_TOKEN_FILE = BASE_DIR / "credentials" / "token_drive_upload.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
FOLDER_LINK = os.getenv(
    "SMARTARCHIVE_DRIVE_FOLDER_ID",
    "https://drive.google.com/drive/folders/16K6lpLuNAzkjyY8Ks-daCJarglmww534?usp=drive_link",
)


@dataclass(frozen=True)
class DemoRecord:
    nama_file: str
    jenis: str
    kategori: str
    tahun: int
    keyword: str


PHOTO_CATEGORIES = {
    "Wisuda": ["wisuda", "toga", "kelulusan", "alumni", "graduation"],
    "Olahraga": ["olahraga", "voli", "futsal", "basket", "turnamen"],
    "Keagamaan": ["keagamaan", "ramadhan", "pengajian", "shalat", "idulfitri"],
    "Seminar": ["seminar", "workshop", "narasumber", "kuliah", "presentasi"],
    "Organisasi": ["organisasi", "rapat", "himpunan", "pengurus", "kepanitiaan"],
}

DOCUMENT_CATEGORIES = {
    "Proposal": ["proposal", "ramadhan", "pengajuan", "program", "kegiatan"],
    "Surat": ["surat", "undangan", "pemberitahuan", "resmi", "administrasi"],
    "Sertifikat": ["sertifikat", "juara", "penghargaan", "prestasi", "kompetisi"],
    "Laporan": ["laporan", "evaluasi", "rekap", "pertanggungjawaban", "kegiatan"],
}


def get_drive_service():
    if OAUTH_CLIENT_FILE.exists():
        credentials = get_oauth_credentials()
        return build("drive", "v3", credentials=credentials)

    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES,
    )
    return build("drive", "v3", credentials=credentials)


def get_oauth_credentials() -> Credentials:
    credentials = None
    if OAUTH_TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(str(OAUTH_TOKEN_FILE), SCOPES)

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(OAUTH_CLIENT_FILE), SCOPES)
        credentials = flow.run_local_server(port=0)
        OAUTH_TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    return credentials


def slugify(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_")


def build_records() -> list[DemoRecord]:
    records: list[DemoRecord] = []
    years = [2023, 2024, 2025, 2026]

    for category, keywords in PHOTO_CATEGORIES.items():
        for index in range(10):
            year = years[(index + len(category)) % len(years)]
            keyword = keywords[index % len(keywords)]
            extension = [".jpg", ".png"][index % 2]
            file_name = f"Foto_{category}_{keyword}_{year}_{index + 1:02d}{extension}"
            records.append(DemoRecord(file_name, "Foto", category, year, " ".join(keywords)))

    document_plan = [
        ("Proposal", 13),
        ("Surat", 13),
        ("Sertifikat", 12),
        ("Laporan", 12),
    ]
    for category, total in document_plan:
        keywords = DOCUMENT_CATEGORIES[category]
        for index in range(total):
            year = years[(index + len(category)) % len(years)]
            keyword = keywords[index % len(keywords)]
            extension = [".pdf", ".docx"][index % 2]
            file_name = f"Dokumen_{category}_{keyword}_{year}_{index + 1:02d}{extension}"
            records.append(DemoRecord(file_name, "Dokumen", category, year, " ".join(keywords)))

    return records


def draw_wrapped_text(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int, font: ImageFont.ImageFont, fill: tuple[int, int, int]) -> None:
    words = text.split()
    line = ""
    for word in words:
        trial = f"{line} {word}".strip()
        bbox = draw.textbbox((x, y), trial, font=font)
        if bbox[2] - bbox[0] <= max_width:
            line = trial
        else:
            draw.text((x, y), line, font=font, fill=fill)
            y += 34
            line = word
    if line:
        draw.text((x, y), line, font=font, fill=fill)


def create_image(record: DemoRecord, path: Path) -> None:
    palettes = {
        "Wisuda": ((35, 83, 105), (232, 210, 126)),
        "Olahraga": ((41, 110, 89), (240, 246, 230)),
        "Keagamaan": ((74, 93, 52), (230, 238, 206)),
        "Seminar": ((49, 85, 132), (225, 236, 247)),
        "Organisasi": ((113, 76, 45), (244, 231, 211)),
    }
    background, accent = palettes.get(record.kategori, ((47, 111, 94), (245, 245, 235)))
    image = Image.new("RGB", (1280, 850), background)
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype("arial.ttf", 58) if Path("C:/Windows/Fonts/arial.ttf").exists() else ImageFont.load_default()
    body_font = ImageFont.truetype("arial.ttf", 34) if Path("C:/Windows/Fonts/arial.ttf").exists() else ImageFont.load_default()

    draw.rectangle((70, 70, 1210, 780), outline=accent, width=8)
    draw.rectangle((95, 95, 1185, 240), fill=accent)
    draw.text((130, 130), f"ARSIP FOTO {record.kategori.upper()}", font=title_font, fill=background)
    draw_wrapped_text(draw, f"Dokumentasi kegiatan {record.kategori} tahun {record.tahun}.", 130, 315, 980, body_font, accent)
    draw.text((130, 650), f"Keyword: {record.keyword}", font=body_font, fill=accent)
    draw.text((130, 705), "SmartArchive AI", font=body_font, fill=accent)
    image.save(path, quality=92)


def escape_pdf_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def create_pdf(record: DemoRecord, path: Path) -> None:
    lines = [
        "SmartArchive AI",
        f"Kategori: {record.kategori}",
        f"Tahun: {record.tahun}",
        f"Jenis: {record.jenis}",
        "",
        f"Dokumen demo untuk arsip {record.kategori}.",
        f"Keyword: {record.keyword}",
    ]
    text_commands = ["BT", "/F1 18 Tf", "72 760 Td"]
    for index, line in enumerate(lines):
        if index:
            text_commands.append("0 -28 Td")
        text_commands.append(f"({escape_pdf_text(line)}) Tj")
    text_commands.append("ET")
    stream = "\n".join(text_commands)
    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        "3 0 obj << /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >> endobj",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        f"5 0 obj << /Length {len(stream.encode('latin-1'))} >> stream\n{stream}\nendstream endobj",
    ]
    content = "%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(content.encode("latin-1")))
        content += obj + "\n"
    xref_start = len(content.encode("latin-1"))
    content += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets[1:]:
        content += f"{offset:010d} 00000 n \n"
    content += f"trailer << /Root 1 0 R /Size {len(objects) + 1} >>\nstartxref\n{xref_start}\n%%EOF"
    path.write_bytes(content.encode("latin-1"))


def create_docx(record: DemoRecord, path: Path) -> None:
    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>SmartArchive AI</w:t></w:r></w:p>
    <w:p><w:r><w:t>Kategori: {record.kategori}</w:t></w:r></w:p>
    <w:p><w:r><w:t>Tahun: {record.tahun}</w:t></w:r></w:p>
    <w:p><w:r><w:t>Dokumen demo untuk arsip {record.kategori}.</w:t></w:r></w:p>
    <w:p><w:r><w:t>Keyword: {record.keyword}</w:t></w:r></w:p>
  </w:body>
</w:document>"""
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("word/document.xml", document_xml)


def create_assets(records: list[DemoRecord]) -> list[Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for record in records:
        path = ASSET_DIR / record.nama_file
        if path.exists():
            paths.append(path)
            continue
        if record.jenis == "Foto":
            create_image(record, path)
        elif path.suffix.lower() == ".pdf":
            create_pdf(record, path)
        else:
            create_docx(record, path)
        paths.append(path)
    return paths


def list_existing_names(service, folder_id: str) -> set[str]:
    names: set[str] = set()
    page_token = None
    while True:
        response = service.files().list(
            q=f"'{folder_id}' in parents and trashed=false",
            spaces="drive",
            fields="nextPageToken, files(name)",
            pageToken=page_token,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()
        names.update(file["name"] for file in response.get("files", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return names


def get_authenticated_email(service) -> str:
    about = service.about().get(fields="user(emailAddress)").execute()
    return about.get("user", {}).get("emailAddress", "akun tidak diketahui")


def ensure_folder_can_receive_uploads(service, folder_id: str) -> None:
    folder = service.files().get(
        fileId=folder_id,
        fields="name,owners(emailAddress),capabilities(canAddChildren,canEdit)",
        supportsAllDrives=True,
    ).execute()
    capabilities = folder.get("capabilities", {})
    if capabilities.get("canAddChildren"):
        return

    authenticated_email = get_authenticated_email(service)
    owner_emails = ", ".join(owner.get("emailAddress", "-") for owner in folder.get("owners", []))
    raise PermissionError(
        f"Akun {authenticated_email} belum bisa upload ke folder '{folder.get('name', folder_id)}'. "
        f"Pemilik folder: {owner_emails}. "
        "Buka folder Google Drive, klik Share, lalu beri akun tersebut akses Editor."
    )


def upload_assets(paths: list[Path], folder_id: str) -> tuple[int, int]:
    service = get_drive_service()
    ensure_folder_can_receive_uploads(service, folder_id)
    existing_names = list_existing_names(service, folder_id)
    uploaded = 0
    skipped = 0

    for path in paths:
        if path.name in existing_names:
            skipped += 1
            continue
        media = MediaFileUpload(str(path), resumable=False)
        try:
            service.files().create(
                body={"name": path.name, "parents": [folder_id]},
                media_body=media,
                fields="id",
                supportsAllDrives=True,
            ).execute()
        except HttpError as exc:
            message = str(exc)
            if "Service Accounts do not have storage quota" in message:
                raise PermissionError(
                    "Google menolak upload karena service account tidak punya storage quota di My Drive. "
                    "Buat OAuth Client JSON, simpan sebagai credentials/oauth_client.json, "
                    "lalu jalankan ulang python populate_drive_demo.py agar upload memakai akun Google kamu."
                ) from exc
            if exc.resp.status == 403:
                raise PermissionError(
                    "Service account belum punya akses Editor ke folder Google Drive. "
                    "Share folder ke smartarchive-ai@smartarchive-499614.iam.gserviceaccount.com sebagai Editor, "
                    "lalu jalankan ulang python populate_drive_demo.py."
                ) from exc
            raise
        uploaded += 1

    return uploaded, skipped


def main() -> None:
    folder_id = extract_folder_id(FOLDER_LINK)
    records = build_records()
    paths = create_assets(records)
    uploaded, skipped = upload_assets(paths, folder_id)
    print(f"Generated: {len(paths)} files")
    print(f"Uploaded: {uploaded} files")
    print(f"Skipped existing: {skipped} files")
    dataframe = sync_google_drive(folder_id, folder_name="Arsip Google Drive")
    print(dataframe["jenis"].value_counts().to_dict())
    print(dataframe["kategori"].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
