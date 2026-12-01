# Klasifikasi Maintenance Perangkat TI (PM vs CM) dengan Random Forest dan XGBoost

Klasifikasi biner jenis pemeliharaan perangkat TI — **Preventive Maintenance (PM)** vs **Corrective Maintenance (CM)** — pada data inventarisasi perangkat proyek X-System (PT XYZ), wilayah Zona 3. Repo ini berisi kode untuk naskah *"Klasifikasi Maintenance Perangkat TI Menggunakan Algoritma Random Forest dan XGBoost Classifier"* (DSI: Jurnal Data Science Indonesia).

## Hasil utama

Data: 15.204 baris (PM 13.219 / CM 1.985), split 80:20 stratified, SMOTE hanya pada data latih, `random_state=42`.

| Skenario | Model | Akurasi | Recall CM | F1 CM |
|---|---|---|---|---|
| Dengan fitur `keterangan` | Random Forest | 100% | 1.00 | 1.00 |
| Dengan fitur `keterangan` | XGBoost | 99,97% | 1.00 | 1.00 |
| Tanpa fitur `keterangan` | Random Forest | 84,21% | 0.28 | 0.32 |
| Tanpa fitur `keterangan` | XGBoost | 85,89% | 0.24 | 0.31 |

Sebagai pembanding, baseline "tebak semua PM" pada data uji memberi akurasi 86,9% (2.644 dari 3.041). Jadi model tanpa `keterangan` belum melampaui baseline mayoritas; kontribusi utama studi ini adalah audit kebocoran data, bukan model prediktif yang siap pakai.

Akurasi ~100% saat `keterangan` dipakai adalah **data leakage**: label `klasifikasi_manual` dibentuk dari aturan yang memakai `keterangan`, sehingga model hanya "menghafal" aturan itu. Hasil tanpa `keterangan` lebih realistis, tetapi kelas CM (minoritas) masih sulit dikenali.

## Struktur repo

```
notebooks/
  01_preprocessing_labeling.ipynb   # pembersihan data, pembentukan kuartal/waktu tunggu, pelabelan PM/CM
  02_modeling_evaluation.ipynb      # RF & XGBoost (dengan/tanpa keterangan), confusion matrix, feature importance, simpan model
app/
  app.py                            # dashboard Streamlit (prediksi + visualisasi)
data/
  README.md                         # skema kolom (data asli TIDAK disertakan)
docs/
  manuscript_DSI.docx               # naskah
```

## Cara menjalankan

Notebook ditulis untuk **Google Colab**.

1. Siapkan data sesuai skema di `data/README.md` (data asli tidak dipublikasikan).
2. Jalankan `01_preprocessing_labeling.ipynb` → menghasilkan `Zona_3_Final_Akhir.csv`.
3. Simpan CSV tersebut di Google Drive (`MyDrive/Zona_3_Final_Akhir.csv`), lalu jalankan `02_modeling_evaluation.ipynb` → menghasilkan folder `models/`.
4. Dashboard: letakkan `models/` dan CSV di lokasi yang sesuai, lalu `streamlit run app/app.py`. Untuk akses publik via ngrok, simpan token di Colab Secrets dengan nama `NGROK_AUTHTOKEN` (jangan ditulis di notebook).

Dependensi lokal: `pip install -r requirements.txt`.

## Catatan data dan metodologi

- Data mentah berasal dari dokumen pengadaan dan catatan lapangan PT XYZ dan **tidak disertakan** di repo ini (data internal). Kolom identitas aset (`asset_id`, `serial_no`, `kode_aset`) juga tidak ditampilkan di output notebook.
- Kuartal dan status evaluasi mengikuti ketentuan perusahaan (batas 14 hari untuk "tepat waktu" dan proporsi 70% tepat waktu / 25% overdue / 5% belum terpenuhi). Perusahaan tidak memiliki perhitungan waktu tunggu, sehingga pada notebook 01 kolom `tanggal_permintaan`, `tanggal_pemenuhan`, dan `waktu_tunggu` **disimulasikan** (`numpy.random`, tanpa seed tetap) agar konsisten dengan ketentuan tersebut, lalu `kuartal_*` dan `status_evaluasi` diturunkan dari tanggal itu. `waktu_tunggu` bukan pengukuran lapangan, dan menjalankan ulang akan menghasilkan nilai berbeda dari yang dipakai di naskah.
- Pelabelan `klasifikasi_manual` pada notebook 01: CM jika `keterangan` ∈ {perlu perbaikan, tidak digunakan, tidak ada di lokasi, di gudang}; PM jika `keterangan` mengandung "baik"; selain itu fallback berdasarkan umur perangkat (>5 tahun = CM).

## Lisensi

Belum ditentukan — tambahkan file `LICENSE` sebelum repo dibuat publik.
