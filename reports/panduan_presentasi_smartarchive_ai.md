# SmartArchive AI: Sistem Pencarian Arsip Foto dan Dokumen Berbasis Decision Tree dengan Antarmuka Chatbot

## Ringkasan Presentasi

Project ini adalah sistem arsip digital berbasis AI yang membantu pengguna mencari foto dan dokumen melalui chatbot. Data file disimpan dan diambil dari Google Drive, metadata disimpan ke CSV dan SQLite, lalu kategori arsip diklasifikasikan dengan algoritma Decision Tree dari Scikit-Learn.

Kalimat pembuka presentasi:
Selamat pagi/siang. Pada kesempatan ini saya akan mempresentasikan project SmartArchive AI, yaitu sistem pencarian arsip foto dan dokumen berbasis Decision Tree dengan antarmuka chatbot. Project ini dibuat untuk menunjukkan penerapan Artificial Intelligence sederhana dalam pengelolaan arsip digital.

## Latar Belakang Masalah

Dalam pengelolaan arsip digital, file sering tersebar di banyak folder dan sulit ditemukan kembali. Pengguna biasanya harus mengingat nama file atau membuka folder satu per satu. Masalah ini menjadi lebih rumit jika arsip terdiri dari foto kegiatan, proposal, surat, sertifikat, dan laporan dari beberapa tahun.

SmartArchive AI dibuat untuk menjawab masalah tersebut dengan cara:

- Mengelola metadata arsip secara terstruktur.
- Mengklasifikasikan file berdasarkan kategori.
- Menyediakan pencarian dengan bahasa alami.
- Menampilkan hasil pencarian beserta link Google Drive.
- Menyediakan dashboard agar data mudah dianalisis.

## Tujuan Project

- Menerapkan algoritma Decision Tree pada kasus klasifikasi arsip digital.
- Membuat chatbot sederhana untuk pencarian foto dan dokumen.
- Menghubungkan metadata arsip dengan Google Drive.
- Menyimpan data dalam CSV dan SQLite.
- Menampilkan statistik arsip melalui dashboard Streamlit.

## Dataset

Dataset minimal mengikuti ketentuan tugas, yaitu 50 data foto dan 50 data dokumen. Data yang digunakan berisi metadata file, bukan isi file secara penuh.

Kolom dataset:

- id
- nama_file
- jenis
- kategori
- tahun
- folder
- tanggal_upload
- link_drive
- keyword

Kategori foto:

- Wisuda
- Olahraga
- Keagamaan
- Seminar
- Organisasi

Kategori dokumen:

- Proposal
- Surat
- Sertifikat
- Laporan

## Alur Sistem

1. File arsip berada di Google Drive.
2. Sistem melakukan sinkronisasi metadata file menggunakan Google Drive API.
3. Metadata disimpan ke CSV dan SQLite.
4. Dataset digunakan untuk melatih model Decision Tree.
5. Pengguna mengetik pertanyaan di chatbot.
6. Chatbot mengambil kata kunci, jenis file, kategori, dan tahun.
7. Sistem mencari file yang cocok di database.
8. Hasil ditampilkan dalam bentuk nama file, kategori, tahun, folder, dan link Google Drive.

## Penjelasan Decision Tree

Decision Tree adalah algoritma klasifikasi yang bekerja seperti pohon keputusan. Model membagi data berdasarkan fitur tertentu sampai menghasilkan prediksi kategori.

Dalam project ini, fitur yang digunakan antara lain:

- Nama file
- Jenis file
- Tahun
- Keyword

Output model adalah kategori arsip, misalnya Wisuda, Proposal, Sertifikat, atau Laporan.

Kalimat presentasi:
Saya menggunakan DecisionTreeClassifier dari Scikit-Learn karena algoritma ini mudah dijelaskan untuk project akademik. Bentuknya menyerupai pohon keputusan, sehingga cocok untuk menunjukkan bagaimana sistem mengambil keputusan berdasarkan fitur metadata file.

## Penjelasan Chatbot

Chatbot pada project ini bukan chatbot generatif, melainkan chatbot pencarian berbasis aturan sederhana. Chatbot membaca query pengguna dan mencari informasi penting.

Contoh query:

- Cari foto wisuda
- Cari proposal ramadhan
- Cari sertifikat juara
- Cari laporan tahun 2026
- Cari foto seminar

Yang dilakukan chatbot:

- Mengambil keyword dari query.
- Mengenali jenis file, misalnya foto atau dokumen.
- Mengenali kategori, misalnya wisuda atau laporan.
- Mengenali tahun jika disebutkan.
- Mencari data yang cocok di database.

Jika tidak ada data yang cocok, sistem menampilkan:

File tidak ditemukan. Silakan gunakan kata kunci lain.

## Penjelasan Google Drive

Google Drive digunakan sebagai tempat penyimpanan file arsip. Sistem mengambil metadata dari Drive, seperti nama file, folder, tanggal upload, dan link file. Dengan cara ini, aplikasi tidak perlu menyimpan file asli di dalam project, tetapi cukup menyimpan metadata dan tautan ke file.

Catatan penting:

- Google Drive API digunakan untuk membaca metadata.
- OAuth digunakan saat perlu mengupload file demo ke folder Drive.
- SQLite tetap digunakan sebagai database lokal agar aplikasi cepat dan bisa berjalan saat demo.

## Penjelasan SQLite

SQLite digunakan sebagai database lokal. Tabel utama bernama files. Data dari Google Drive disinkronkan ke SQLite agar dashboard, chatbot, dan model AI membaca sumber data yang sama.

Alasan memakai SQLite:

- Ringan dan tidak perlu server database.
- Cocok untuk project akademik.
- Mudah dipresentasikan.
- Bisa dikembangkan ke MySQL atau PostgreSQL jika project diperbesar.

## Penjelasan Dashboard

Dashboard dibuat dengan Streamlit. Fungsi dashboard adalah menampilkan gambaran umum data arsip.

Fitur dashboard:

- Total file arsip.
- Jumlah foto.
- Jumlah dokumen.
- Statistik kategori.
- Distribusi tahun.
- Preview data arsip.
- Halaman chatbot.
- Halaman model AI.
- Halaman sinkronisasi Google Drive.

## Skenario Demo

Urutan demo yang disarankan:

1. Jalankan aplikasi dengan run_app.bat.
2. Tunjukkan dashboard dan jumlah data.
3. Buka halaman Dataset untuk memperlihatkan metadata file.
4. Buka halaman Model AI untuk memperlihatkan akurasi dan contoh prediksi.
5. Buka halaman Chatbot.
6. Coba query: Cari foto wisuda.
7. Coba query: Cari proposal ramadhan.
8. Coba query: Cari laporan tahun 2026.
9. Klik link Google Drive pada hasil pencarian.
10. Jelaskan bahwa data berasal dari Google Drive dan disimpan ke SQLite.

## Kelebihan Project

- Menggunakan algoritma AI nyata, yaitu DecisionTreeClassifier.
- Memiliki chatbot pencarian bahasa alami.
- Terhubung dengan Google Drive.
- Data tersimpan dalam CSV dan SQLite.
- Dashboard mudah dipahami.
- Struktur kode modular dan bisa dikembangkan.

## Keterbatasan Project

- Chatbot masih berbasis keyword sederhana.
- Klasifikasi sangat bergantung pada nama file dan keyword.
- Belum menggunakan OCR untuk membaca isi dokumen.
- Belum menggunakan semantic search.
- Belum ada sistem login multi-user.

## Pengembangan Selanjutnya

- Menambahkan OCR untuk membaca isi PDF atau gambar.
- Menggunakan semantic search agar pencarian lebih fleksibel.
- Menambahkan autentikasi pengguna.
- Menghubungkan metadata dengan Google Sheets.
- Membuat fitur upload langsung dari dashboard.
- Mengembangkan sistem menjadi aplikasi multi-user.

## Contoh Pertanyaan Dosen dan Jawaban

Pertanyaan: Mengapa menggunakan Decision Tree?
Jawaban: Karena Decision Tree mudah dipahami, cocok untuk klasifikasi sederhana, dan dapat menjelaskan proses pengambilan keputusan berdasarkan fitur metadata seperti nama file, jenis, tahun, dan keyword.

Pertanyaan: Apakah chatbot ini memakai AI generatif?
Jawaban: Tidak. Chatbot ini adalah chatbot pencarian berbasis natural language sederhana. AI utama pada project ini ada pada klasifikasi kategori menggunakan DecisionTreeClassifier.

Pertanyaan: Apa peran Google Drive?
Jawaban: Google Drive digunakan sebagai penyimpanan file asli. Aplikasi mengambil metadata dan link file dari Google Drive, lalu metadata tersebut digunakan untuk pencarian dan klasifikasi.

Pertanyaan: Mengapa masih memakai SQLite?
Jawaban: SQLite digunakan sebagai database lokal agar aplikasi ringan, cepat, dan mudah dijalankan untuk demo. Untuk pengembangan lebih besar, database bisa diganti ke MySQL atau PostgreSQL.

Pertanyaan: Bagaimana jika file tidak ditemukan?
Jawaban: Sistem akan menampilkan pesan bahwa file tidak ditemukan dan pengguna diminta memakai kata kunci lain.

## Penutup Presentasi

Kesimpulannya, SmartArchive AI menunjukkan penerapan Artificial Intelligence sederhana pada pengelolaan arsip digital. Sistem ini menggabungkan Decision Tree, chatbot, Google Drive, SQLite, dan dashboard Streamlit sehingga pengguna dapat mencari arsip foto maupun dokumen dengan lebih cepat dan mudah.
