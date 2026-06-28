# SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot

SmartArchive AI adalah aplikasi akademik untuk tugas Pengantar Kecerdasan Buatan. Sistem ini mencari arsip foto dan dokumen melalui chatbot bahasa alami, mengelola metadata arsip, menampilkan dashboard statistik, dan mengklasifikasikan kategori file menggunakan `DecisionTreeClassifier`.

## Fitur Utama

- Dashboard jumlah file, foto, dokumen, kategori, dan tahun
- Chatbot pencarian natural language
- Dataset CSV dengan minimal 50 foto dan 50 dokumen
- SQLite database `archive.db`
- Model Scikit-Learn `DecisionTreeClassifier`
- Hasil pencarian dengan tautan Google Drive
- Panduan integrasi Google Drive asli
- File `.bat` agar aplikasi bisa dijalankan dengan klik dua kali

## Struktur Project

- `app.py`: aplikasi Streamlit
- `smart_archive/`: modul aplikasi
- `data/dataset_arsip.csv`: dataset metadata arsip
- `database/archive.db`: database SQLite
- `models/trained_model.pkl`: model Decision Tree terlatih
- `docs/google_drive_integration.md`: panduan koneksi Google Drive asli
- `reports/laporan_proyek.md`: laporan akademik ringkas
- `run_app.bat`: launcher Windows
- `tests/smoke_test.py`: pengujian dasar

## Cara Menjalankan

Cara paling mudah:

```powershell
run_app.bat
```

Cara manual:

```powershell
python -m pip install -r requirements.txt
python -c "from smart_archive.bootstrap import build_project_assets; build_project_assets()"
python -m streamlit run app.py
```

Jika muncul pertanyaan email dari Streamlit, tekan `Enter` untuk melewati.

## Menggunakan Data Google Drive Asli

1. Pastikan file credential tersedia di `credentials/service_account.json`.
2. Pastikan folder Google Drive sudah dishare ke email service account.
3. Jalankan aplikasi.
4. Buka menu `Google Drive`.
5. Isi `Folder ID atau Link Google Drive`.
6. Klik `Sinkronkan Sekarang`.

Setelah sinkronisasi sukses, aplikasi otomatis memperbarui:

- `data/dataset_arsip.csv`
- `database/archive.db`
- `models/trained_model.pkl`

Dashboard, halaman dataset, chatbot, dan model AI akan membaca data Google Drive yang sama.

## Mengisi Folder Drive dengan 100 File Demo

Untuk memenuhi tugas 50 foto dan 50 dokumen, project menyediakan generator:

```powershell
python populate_drive_demo.py
```

Jika muncul error `Service Accounts do not have storage quota`, gunakan OAuth upload. Ikuti panduan di `docs/oauth_upload_setup.md`, lalu jalankan ulang perintah di atas.

## Contoh Query Chatbot

- Cari foto wisuda
- Cari proposal ramadhan
- Cari sertifikat juara
- Cari laporan tahun 2026
- Cari foto seminar

Jika data tidak ditemukan, sistem akan menampilkan:

```text
File tidak ditemukan. Silakan gunakan kata kunci lain.
```

## Testing

Jalankan pengujian dasar:

```powershell
python tests/smoke_test.py
```

Pengujian ini mengecek dataset, SQLite, model Decision Tree, akurasi, dan query chatbot contoh.

## Catatan Google Drive

Jika belum melakukan sinkronisasi, aplikasi memakai dataset demo lokal. Setelah sinkronisasi berhasil, dataset aktif berasal dari Google Drive. Jangan upload file `credentials/service_account.json`, `credentials/oauth_client.json`, atau `credentials/token_drive_upload.json` ke repository publik.
