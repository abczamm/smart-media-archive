# Panduan Integrasi Google Drive Asli

Panduan ini menjelaskan cara menghubungkan SmartArchive AI dengan Google Drive sungguhan agar metadata file asli bisa tampil di dashboard dan chatbot.

## 1. Siapkan Google Cloud Project

1. Buka Google Cloud Console.
2. Buat project baru, misalnya `SmartArchive AI`.
3. Aktifkan API berikut:
   - Google Drive API
   - Google Sheets API, jika ingin metadata juga masuk ke Google Sheets

## 2. Pilih Metode Credential

Untuk demo kelas, opsi paling mudah adalah Service Account.

Langkah Service Account:

1. Buka menu IAM & Admin.
2. Buat Service Account baru.
3. Buat key JSON.
4. Unduh file JSON.
5. Simpan sebagai:

```text
credentials/service_account.json
```

6. Buka folder Google Drive yang berisi arsip.
7. Share folder tersebut ke email service account.

## 3. Install Library Tambahan

```powershell
python -m pip install google-api-python-client google-auth google-auth-httplib2 google-auth-oauthlib
```

Library ini hanya diperlukan jika ingin membaca Google Drive sungguhan.

## 4. Metadata yang Dibaca

Metadata Google Drive perlu dipetakan ke struktur database project:

| Google Drive | Kolom Project |
| --- | --- |
| `name` | `nama_file` |
| `mimeType` | `jenis` |
| folder path | `folder` |
| `createdTime` atau `modifiedTime` | `tanggal_upload` |
| `webViewLink` | `link_drive` |

Kolom `kategori`, `tahun`, dan `keyword` dapat dibuat dari nama file atau diisi melalui Google Sheets.

## 5. Alur Sinkronisasi di Aplikasi

1. Jalankan aplikasi dengan `run_app.bat`.
2. Buka menu `Google Drive`.
3. Masukkan link folder Google Drive atau Folder ID Google Drive.
4. Klik `Sinkronkan Sekarang`.
5. Buka menu `Dashboard`, `Dataset`, atau `Chatbot` untuk melihat data yang sudah diperbarui.

Setelah sinkronisasi, aplikasi memperbarui CSV, SQLite, dan model Decision Tree secara otomatis.

## 6. Alur Sinkronisasi Manual

1. Ambil daftar file dari Google Drive folder.
2. Ubah metadata Drive menjadi format dataset.
3. Simpan ke `data/dataset_arsip.csv`.
4. Masukkan data ke `database/archive.db`.
5. Latih ulang model `models/trained_model.pkl`.
6. Jalankan ulang Streamlit.

Perintah retrain setelah data diperbarui:

```powershell
python sync_drive.py
```

## 7. Contoh Kode Sinkronisasi

Contoh sederhana konsep pengambilan metadata:

```python
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
SERVICE_ACCOUNT_FILE = "credentials/service_account.json"
FOLDER_ID = "ISI_FOLDER_ID_GOOGLE_DRIVE"

credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES,
)

service = build("drive", "v3", credentials=credentials)
response = service.files().list(
    q=f"'{FOLDER_ID}' in parents and trashed=false",
    fields="files(id, name, mimeType, createdTime, webViewLink)",
).execute()

for file in response.get("files", []):
    print(file["name"], file["webViewLink"])
```

## 8. Rekomendasi Google Sheets

Jika dosen ingin melihat indeks metadata dengan mudah, gunakan Google Sheets sebagai tabel manual:

| nama_file | jenis | kategori | tahun | folder | tanggal_upload | link_drive | keyword |
| --- | --- | --- | --- | --- | --- | --- | --- |

Google Sheets cocok untuk koreksi manual kategori dan keyword sebelum data dilatih ulang.

## 9. Catatan Presentasi

Untuk presentasi tanpa internet atau credential, gunakan dataset demo bawaan. Untuk presentasi dengan Google Drive asli, siapkan credential dan folder Drive sebelum kelas dimulai agar aplikasi tidak terhambat proses login.

Jangan upload file `credentials/service_account.json` ke repository publik karena file tersebut berisi akses service account.
