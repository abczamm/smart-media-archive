# Setup OAuth Upload Google Drive

Service account bisa membaca folder Drive, tetapi Google menolak upload ke folder My Drive biasa karena service account tidak punya storage quota. Untuk upload 100 file demo ke folder My Drive, gunakan OAuth Client milik akun Google kamu.

## Langkah Google Cloud

1. Buka Google Cloud Console.
2. Pilih project yang sama dengan service account.
3. Buka `APIs & Services` > `Credentials`.
4. Klik `Create Credentials` > `OAuth client ID`.
5. Jika diminta, konfigurasi `OAuth consent screen` dulu.
6. Pilih application type `Desktop app`.
7. Download file JSON.
8. Simpan file tersebut sebagai:

```text
credentials/oauth_client.json
```

## Jalankan Upload

Setelah file OAuth tersedia, jalankan:

```powershell
python populate_drive_demo.py
```

Browser akan terbuka untuk login Google. Login dengan akun yang memiliki akses Editor ke folder Drive tujuan. Setelah sukses, token login disimpan di:

```text
credentials/token_drive_upload.json
```

File token ini jangan diupload ke repository publik.

## Alternatif

Jika tidak ingin memakai OAuth, pindahkan folder ke Google Shared Drive dan beri service account akses `Content manager`. Pada Shared Drive, file bisa dimiliki oleh drive bersama, bukan oleh service account.

