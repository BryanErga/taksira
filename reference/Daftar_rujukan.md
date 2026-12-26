# Daftar rujukan: studi yang memakai UK Used Cars

Disusun 16 Desember 2026. Dataset kita: [100,000 UK Used Car Data set](https://www.kaggle.com/datasets/adityadesai13/used-car-dataset-ford-and-mercedes), sembilan file merek, 99.187 baris sebelum dibersihkan.

PDF-nya tidak disertakan di repo karena hak cipta penerbit; unduh lewat tautan di bawah.

## Ringkasan

- **Jurnal Indonesia yang memakai dataset ini hanya memakai file Toyota.** Tidak ditemukan yang memakai sembilan merek. Pencarian dilakukan lewat mesin pencari web, bukan pencarian menyeluruh di Google Scholar atau SINTA, jadi bisa ada yang terlewat.
- **Satu-satunya paper gabungan banyak merek** (Guo & Zhang, 2024) hasilnya tidak bisa dipakai sebagai pembanding angka (lihat catatannya).
- **Pembanding gabungan sembilan merek dalam £ hanya ada dari project GitHub**, yang tidak melalui penelaahan sejawat.

## 1. Jurnal Indonesia

| Studi | Data | Metode dan validasi | Hasil yang ditulis | Catatan |
|---|---|---|---|---|
| **Syukur & Faisal (2023)**, *Penerapan Model Regresi Linear Untuk Estimasi Mobil Bekas Menggunakan Bahasa Python*, Euler 11(2), 182-191. [DOI](https://doi.org/10.37905/euler.v11i2.20698), [PDF](https://ejurnal.ung.ac.id/index.php/Euler/article/download/20698/7641) | `toyota.csv`, 6.738 baris. **Pasti dataset ini** (tautan Kaggle ditulis di hlm. 184) | Regresi linear; 80/20 (5.390/1.348, hlm. 187) | "Akurasi 0,76%" (hlm. 189) | Metrik tidak jelas: kemungkinan skor 0,76 (R²) yang salah ditulis sebagai persen. Jumlah baris juga ditulis 6735 (hlm. 186). Tidak ada MAE atau baseline |
| **Saputra, Martanto & Hayati (2024)**, *Estimasi Harga Mobil Bekas Toyota Yaris Menggunakan Algoritma Regresi Linier*, JATI 8(2), mulai hlm. 1696. [PDF](https://ejournal.itn.ac.id/index.php/jati/article/download/8344/5257/) | Toyota Yaris dari Kaggle, 2.111 baris (hlm. 1699). **Sangat mungkin dataset ini** (nama kolom sama; di `toyota.csv` kita Yaris ada 2.122 baris), tetapi tautan sumber tidak ditemukan di teks | Regresi linear; 70/30 (hlm. 1700) | R² 0,861; RMSE 941,5; MSE 886.503 (hlm. 1700) | Hanya satu model mobil. Tidak ada MAE atau baseline yang ditemukan. `year` di Tabel 1 naskah 2 tahun lebih besar daripada di `toyota.csv` kita (16 pasang year-harga dicocokkan, semuanya begitu); penyebabnya tidak dijelaskan. Naskah menulis "MSE 886,503"; koma itu dibaca sebagai pemisah ribuan, karena RMSE² sekitar 886 ribu |

### Naskah belum didapat
- **Maulana dkk.**, *Implementasi Algoritma Random Forest Regression untuk Estimasi Harga Mobil Bekas Merek Toyota*, Jinteks 7(3). [Halaman jurnal](https://jurnal.uts.ac.id/index.php/JINTEKS/article/view/6439), [ResearchGate](https://www.researchgate.net/publication/394917543_IMPLEMENTASI_ALGORITMA_RANDOM_FOREST_REGRESSION_UNTUK_ESTIMASI_HARGA_MOBIL_BEKAS_MEREK_TOYOTA). **Tidak bisa diperoleh** (16 Desember 2026: situs menolak unduhan otomatis, dan lewat browser juga gagal diunduh). Isinya tidak diverifikasi, jadi tidak dikutip dan tidak dijadikan pembanding.
- **Skripsi Gunadarma**, *Implementasi Machine Learning Menggunakan Algoritma Random Forest Regression Untuk Memprediksi Harga Mobil Bekas*. [Halaman](https://library.gunadarma.ac.id/repository/implementasi-machine-learning-menggunakan-algoritma-random-forest-regression-untuk-memprediksi-harga-mobil-bekas-skripsi). Belum diperiksa.

## 2. Jurnal dan prosiding internasional

| Studi | Data | Metode dan validasi | Hasil yang ditulis | Catatan |
|---|---|---|---|---|
| **Guo & Zhang (2024)**, *Revolutionizing the used car market: Predicting prices with XGBoost*, Applied and Computational Engineering 48, 173-180. [DOI](https://doi.org/10.54254/2755-2721/48/20241349), [PDF](https://ace.ewaoa.com/article/view/10972.pdf) | **Pasti dataset ini** (tautan Kaggle di hlm. 174), "sebelas merek" | XGBoost, regresi linear, Lasso, Decision Tree, ExtraTrees; 80/20 (88.548/22.137) | XGBoost R² 0,9817; MAE 0,1885; MSE 0,0665 (Tabel 3, hlm. 178) | **Jangan dikutip angkanya**, lihat di bawah |
| **Wang (2024)**, *Price Prediction of Ford Cars Applying Multiple Machine Learning Methods*, ECAI 2024, mulai hlm. 280. [PDF](https://www.scitepress.org/Papers/2024/132148/132148.pdf) | Ford dari Kaggle, 17.966 baris (`ford.csv` kita 17.965). **Mungkin turunan dataset ini**, tautan sumber tidak ditemukan | Regresi linear, Decision Tree, Random Forest, XGBoost, dengan cross-validation | XGBoost R² 0,9347; MAE 0,0152 (Tabel 3, hlm. 284) | Harga diskala (MinMaxScaler), jadi MAE bukan dalam £. Menyebut harga dalam dolar AS (hlm. 281), berbeda dari asumsi kita (£, pasar Inggris) |

**Masalah pada Guo & Zhang:**
- Dataset hanya punya sembilan merek. "Sebelas" kemungkinan karena `cclass.csv` dan `focus.csv` ikut digabung, yang barisnya sebagian besar sudah ada di file Mercedes dan Ford. Jika benar, baris kembar bisa berada di data latih dan uji sekaligus (kebocoran). Ini dugaan: jumlah mereka (110.976) tidak cocok persis dengan hitungan kita. Naskah juga menyebut ada dua kolom untuk karakteristik yang sama (hlm. 174), ciri file `unclean` (`mileage` dan `mileage2`), jadi file mentah itu mungkin ikut digabung.
- Jumlah data tidak konsisten: data latih dan uji berjumlah 110.685, sedangkan hlm. 178 menyebut data menyusut menjadi 89.054.
- Tabel 3 tidak konsisten: ExtraTrees punya MAE dan MSE **lebih kecil** daripada XGBoost, tetapi R²-nya lebih rendah.
- MAE dan MSE dalam skala ternormalisasi, bukan £.

## 3. Project GitHub (informal, bukan jurnal)

Angka diambil dari README, tidak kami jalankan ulang.

| Project | Data | Model terbaik (data uji) | Baseline/pembanding | Catatan |
|---|---|---|---|---|
| [Suman-Acharyya](https://github.com/Suman-Acharyya/car-price-prediction) | 9 merek, 97.703 baris | Random Forest: MAE £1.175, R² 0,957 | Regresi linear: MAE £2.257 | Membuang 1.484 baris duplikat dan tidak valid; 80/20 |
| [devloopcode](https://github.com/devloopcode/car_price_prediction) | 9 merek, 97.441 baris | Random Forest: MAE £1.128, R² 0,964 | Regresi linear: MAE £2.860 | Duplikat dibuang sebelum split; 80/20 |
| [knanihedi22-commits](https://github.com/knanihedi22-commits/car-price-predictor) | 9 merek, 95.497 baris | XGBoost: MAE £1.032, R² 0,966 | Ridge: CV MAE £1.538 | Juga membuang harga ekstrem (persentil 1-99), sehingga MAE tidak setara. CV MAE XGBoost £1.240 berasal dari model sebelum tuning, jadi tidak setara dengan MAE uji model yang sudah di-tuning |
| [IshitaSajeev](https://github.com/IshitaSajeev/used-car-price-prediction) | Audi saja, 10.513 baris | CatBoost: MAE £1.389, R² 0,960 | Rata-rata harga: MAE £8.362 | Alurnya mirip rencana kita (duplikat dibuang, encoding setelah split) |

## 4. Sudah diperiksa, tetapi bukan dataset yang sama

Tidak dipakai sebagai pembanding angka:
- [Huang (2025)](https://www.scitepress.org/Papers/2025/138290/138290.pdf): mobil bekas Inggris, 3.685 baris dengan kolom berbeda. **Dikutip di notebook 1.1** sebagai latar belakang saja, bukan pembanding angka.
- [arXiv 2310.13966](https://arxiv.org/pdf/2310.13966): memakai dataset Kaggle lain (`kukuroo3`) dengan sembilan merek yang sama; fokusnya *transfer learning*.
- Jurnal Indonesia bertema serupa dengan data lain: JINRPL Unwahas, LINIER, JIMIK (India), CoSciTech (cintamobil), Jupiter Polsri, JIRSI, TRIDI (OLX), JAIC, TIN, JSI TGD (8.128 baris), Collabits (5.000 baris).

## 5. Cara studi menangani masalah data yang kita temukan

Dibaca dari naskah (jurnal) dan README (GitHub; kodenya tidak diperiksa). "Tidak disebut" berarti tidak ditemukan di teks yang dibaca, belum tentu tidak dilakukan.

### Jurnal

| Masalah | Syukur & Faisal (Toyota) | Saputra dkk. (Yaris) | Guo & Zhang (gabungan) | Wang (Ford) |
|---|---|---|---|---|
| Duplikat | Tidak disebut | Tidak disebut | Tidak disebut | Disebut "relatif sedikit"; tidak disebut dibuang |
| Fitur sama, harga beda | Tidak disebut | Tidak disebut | Tidak disebut | Tidak disebut |
| Nilai kosong | Rencana diperiksa; hasil tidak dilaporkan | Diperiksa, tidak ada | Nilai tak pasti dibuang | Diperiksa, tidak ada |
| `year` janggal | Tidak disebut | Tidak disebut | 2060 disebut mustahil; nilai ekstrem dibuang (ambang tidak ditulis) | Tidak disebut |
| Nilai 0 (`engineSize`, `tax`) | Tidak disebut | Tidak disebut | Nilai 0 dijadikan NaN, lalu dibuang | `tax` dan `engineSize` dijadikan kategori (hlm. 281) |
| `model` dan kategori langka | `model`, `transmission`, `fuelType` dibuang | Hanya satu model; kategori jadi angka 0/1/2 | One-hot | Kategori di bawah 5% digabung "Other"; one-hot |
| Harga miring atau ekstrem | Tidak disebut | Tidak disebut | Harga di atas Q3 + 1,5 x IQR dibuang dari seluruh data; tanpa log | Diskala MinMax; tanpa log |
| Pembagian data | 80/20; naskah juga menulis model dibuat dari data testing (hlm. 186), artinya tidak jelas | 70/30 | 80/20; parameter dipilih dari akurasi tertinggi pada data uji (hlm. 177) | Cross-validation; porsi tidak ditulis |

### Project GitHub

| Masalah | Suman-Acharyya | devloopcode | knanihedi22 | IshitaSajeev (Audi) |
|---|---|---|---|---|
| Duplikat | Dibuang | Dibuang sebelum split | Dibuang | Dibuang (103) |
| Fitur sama, harga beda | Tidak disebut | Tidak disebut | Tidak disebut | Tidak disebut |
| Nilai kosong | Tidak disebut | Tidak disebut | Dibuang | Tidak disebut |
| `year` janggal | 2060 dan 1970 dibuang | `year` < 1990 dibuang | "Nilai mustahil" dibuang | Tidak disebut |
| `engineSize` 0 | Kemungkinan tidak dibuang (lihat bawah tabel) | Dibuang | Tidak disebut rinci | Dibuang (52) |
| `mpg` janggal, `tax` 0 | Tidak disebut | Tidak disebut | Tidak disebut | Tidak disebut |
| `model` dan kategori langka | One-hot (`handle_unknown="ignore"`) | One-hot; target encoding disebut sebagai saran | One-hot | One-hot; spasi `model` dirapikan |
| Harga miring atau ekstrem | Tidak disebut | Tidak disebut | Persentil 1-99 dibuang; log | Log disebut sebagai saran lanjutan |
| Pembagian data | 80/20 | Acak 80/20 | 20% uji; CV 3-fold | 80/20; CV 5-fold |

Suman membuang 1.484 baris (99.187 menjadi 97.703), sedangkan salinan persis di data kita saja 1.475, jadi paling banyak 9 baris lain ikut terbuang. Sebagian besar dari 273 baris `engineSize` 0 tampaknya tetap dipakai.

Tidak ada satu pun dari delapan studi ini yang menyebut pembagian data per kelompok.

## Arti untuk notebook kita

- **Perbandingan dengan studi lain dilewati di notebook (keputusan 2026-12-18)**; kalau dibuat kelak, harus setara: MAE dalam £ hanya bisa dibandingkan jika cakupannya sama. Untuk studi Toyota, salah satu opsinya menghitung skor model kita pada baris Toyota di data uji. Belum diputuskan.
- **R² sekitar 0,95 muncul di beberapa project yang membuang duplikat**, jadi angka setinggi itu tidak otomatis berarti bocor pada data ini. Tetap periksa sendiri.
- **Kisaran MAE project sembilan merek sekitar £1.000-1.200.** Ini gambaran kasar, bukan target, karena pembersihan datanya berbeda-beda.
