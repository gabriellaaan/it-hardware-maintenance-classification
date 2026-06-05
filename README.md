# 🛰️ Prediksi Risiko Kebakaran Hutan dan Lahan di Kalimantan Timur Menggunakan Arsitektur TabNet dan Explainable AI (XAI)

Repositori ini mendokumentasikan kode pemrograman (*source code*) dan *pipeline* data science lengkap untuk penelitian tugas akhir/skripsi mengenai pemodelan prediktif risiko Kebakaran Hutan dan Lahan (Karhutla) di Provinsi Kalimantan Timur, termasuk kawasan Ibu Kota Nusantara (IKN). Penelitian ini menggunakan data historis multidimensi dengan rentang waktu dari tahun **2021 hingga 2025**.

---

## 📌 Latar Belakang & Urgensi Penelitian

Kebakaran hutan dan lahan merupakan salah satu bencana ekologis kronis di Kalimantan Timur yang berdampak masif terhadap stabilitas ekosistem dan keamanan wilayah strategis nasional. 

Penelitian ini hadir untuk menyelesaikan *research gap* terkait keterbatasan sifat *black-box* (nontransparan) pada model *tree-based* konvensional seperti **Random Forest** dan **XGBoost** dalam konteks prediksi spasial. Dengan mengimplementasikan arsitektur *deep learning* **TabNet**, penelitian ini tidak hanya berfokus pada keunggulan akurasi performa model, melainkan juga menawarkan aspek interpretabilitas yang akuntabel melalui mekanisme *attention masking* (*Explainable AI*).

Luaran akhir dari proyek riset ini ditransformasikan menjadi sebuah **Instrumen Mitigasi Digital** berupa peta proyeksi risiko berbasis grid beresolusi tinggi guna mendukung pengambilan kebijakan pencegahan bencana yang lebih taktis dan berbasis data (*data-driven*).

---

## 🗺️ Struktur Dataset Spasial (Resolusi Grid 1 km)

Seluruh proses ekstraksi, transformasi, dan pembersihan data (*data engineering*) dilakukan secara komputasi awan melalui **Google Earth Engine (GEE)**. Semua variabel diselaraskan ke dalam unit analisis grid berukuran **1 km x 1 km** (*multi-band raster stack*) yang mencakup 4 pilar variabel utama:

1. **Target Label**: Data *hotspot* harian dari NASA FIRMS (VIIRS S-NPP $\ge$ 40% Confidence) yang di-binarisasi dan di-kompilasi secara tahunan menggunakan fungsi nilai maksimum (`.max()`).
2. **Variabel Meteorologi**: Data Copernicus ERA5-Land yang merepresentasikan interaksi atmosferik tahunan, terdiri atas *Suhu Udara* (2m Temperature [Mean]), *Kelembapan Tanah* (Volumetric Soil Water Layer 1 [Mean]), dan *Akumulasi Curah Hujan Tahunan* (Total Precipitation [Sum]).
3. **Variabel Biofisik**: Data dinamika vegetasi dan tutupan lahan melalui indeks MODIS NDVI (`MOD13Q1`) dan MODIS Land Cover (`MCD12Q1`).
4. **Variabel Antropogenik & Topografi**: Data proksi aktivitas manusia berupa matriks *Euclidean Distance* dari jaringan jalan (OpenStreetMap) dan pusat pemukiman (JRC GHSL), serta karakteristik geomorfologi bumi berupa *Elevasi* dan *Slope* dari SRTM 30m.

---

## 📂 Struktur Repositori

* `data_preprocessing/` : Berisi skrip otomasi GEE (Python API) untuk melakukan *filtering*, *resampling*, *reprojection*, serta *layer stacking* data spasial lima tahunan (2021-2025).
* `modeling/` : Berisi *Jupyter Notebook* untuk proses pelatihan, *hyperparameter tuning*, dan komparasi performa antara model TabNet, Random Forest, dan XGBoost.
* `visualization/` : Berisi skrip rekonstruksi spasial untuk mengubah *output dataframe* prediksi model menjadi visualisasi peta risiko digital (*risk assessment mapping*).

---

## 🚀 Pipeline Metodologi

1. **Fase 1: Spatially-Consistent Resampling** -> Menyelaraskan seluruh dataset raster dari berbagai resolusi spasial asli (skala ~11 km hingga 30 m) menjadi resolusi seragam 1 km menggunakan metode interpolasi *bilinear*.
2. **Fase 2: Target Binarization** -> Transformasi data titik api menjadi label biner (1 untuk kejadian karhutla, 0 untuk kondisi aman) secara presisi guna menghindari efek peluluhan nilai (*data dilution*).
3. **Fase 3: Deep Tabular Learning** -> Melatih arsitektur TabNet menggunakan komponen *Attentive Transformer* untuk menangani karakteristik data tabular spasial yang tidak seimbang (*imbalanced data*).
4. **Fase 4: Interpretability Extraction (XAI)** -> Mengekstrak bobot *attention mask* pasca-pelatihan untuk mengkuantifikasi kontribusi serta pengaruh mutlak dari masing-masing prediktor terhadap potensi karhutla di setiap grid.
