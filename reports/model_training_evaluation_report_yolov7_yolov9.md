## Perbandingan YOLOv7 vs YOLOv9 pada Deteksi Objek Antibiogram

## 1. Abstrak
Laporan ini menyajikan hasil training dan evaluasi dua model deteksi objek, yaitu YOLOv7 dan YOLOv9, pada dataset antibiotik disk dan zona inhibisi (antibiogram). Eksperimen menunjukkan bahwa kedua model mencapai performa tinggi pada mAP@0.5 (lebih dari 0.82), dengan karakteristik yang berbeda: YOLOv9 unggul pada mAP@0.5:0.95 (lokalisasi lebih presisi lintas IoU), sementara YOLOv7 menunjukkan recall akhir yang lebih baik. Secara keseluruhan, model terbaik berdasarkan mAP@0.5 adalah YOLOv9 pada epoch 120, sedangkan model paling seimbang antara precision dan recall akhir diperoleh oleh YOLOv7 pada epoch 179.

## 2. Dataset dan Protokol Eksperimen

### 2.1 Dataset
- Domain: Citra antibiogram.
- Kelas objek:
  - Kelas 0: ab disk
  - Kelas 1: inhibition zone
- Format anotasi: Pascal VOC XML dikonversi ke YOLO format.
- Split data:
  - Train images: 232
  - Validation images: 59
  - Train labels: 232
  - Validation labels: 59
- Distribusi instance label:
  - ab disk: 1691 instance
  - inhibition zone: 1644 instance

### 2.2 Setup Eksperimen
- Ukuran citra input: 640
- Jumlah epoch: 180 (0-179)
- Device: GPU (CUDA) saat training utama
- Evaluasi utama menggunakan metrik:
  - Precision
  - Recall
  - mAP@0.5
  - mAP@0.5:0.95

### 2.3 Alasan Pemilihan Setup Eksperimen
- **Input 640** dipilih karena memberi kompromi baik antara detail spasial dan biaya komputasi. Untuk objek seperti ab disk dan zona inhibisi, resolusi yang terlalu kecil berisiko menghilangkan batas objek, sedangkan resolusi terlalu besar meningkatkan waktu training dan kebutuhan memori.
- **Training 180 epoch** digunakan agar model memiliki waktu cukup untuk konvergen pada dataset berukuran menengah. Jumlah epoch ini juga memadai untuk mengamati fase awal, pertengahan, hingga stabilisasi performa.
- **GPU (CUDA)** dipakai untuk mempercepat training dan menjaga eksperimen tetap praktis dijalankan ulang. Pemakaian GPU juga memungkinkan pengaturan batch/image size yang tetap representatif.
- **Split train/val tetap (232/59)** dipilih untuk menjaga keterbandingan langsung antara YOLOv7 dan YOLOv9 pada data yang sama. Dengan ini, perbedaan hasil lebih merefleksikan perbedaan arsitektur/model, bukan perbedaan data uji.
- **Pretrained initialization** dipakai agar pelatihan lebih stabil dan cepat konvergen dibanding training from scratch, terutama saat jumlah data tidak sangat besar.
- **Pipeline robust di notebook** (logging, fallback pembacaan kolom metrik, dan validasi artefak) dipakai untuk memastikan eksperimen dapat direproduksi dan kegagalan mudah ditelusuri.

## 3. Artefak Eksperimen yang Tersedia

### 3.1 YOLOv7
- Direktori run utama: `external/yolov7/runs/train/antibiogram_improved_640`
- Bobot terbaik: `external/yolov7/runs/train/antibiogram_improved_640/weights/best.pt`
- Ukuran bobot terbaik: 74,790,111 bytes (~71.32 MB)
- Artefak evaluasi/visual:
  - `results.txt`, `results.png`
  - `PR_curve.png`, `P_curve.png`, `R_curve.png`, `F1_curve.png`
  - `confusion_matrix.png`
  - `test_batch*_pred.jpg` dan `test_batch*_labels.jpg`

### 3.2 YOLOv9
- Direktori run utama: `external/yolov9/runs/train/antibiogram_yolov9_clean`
- Bobot terbaik: `external/yolov9/runs/train/antibiogram_yolov9_clean/weights/best.pt`
- Ukuran bobot terbaik: 204,613,805 bytes (~195.13 MB)
- Artefak evaluasi/visual:
  - `results.csv`, `results.png`
  - `PR_curve.png`, `P_curve.png`, `R_curve.png`, `F1_curve.png`
  - `confusion_matrix.png`
- Catatan waktu training yang tercatat di notebook: 89.90 menit (exit code 0)

## 4. Hasil Kuantitatif

### 4.1 Performa Akhir (Epoch Terakhir)

| Model | Epoch Akhir | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---:|---:|---:|---:|---:|
| YOLOv7 | 179 | 0.9478 | 0.7850 | 0.8379 | 0.6942 |
| YOLOv9 | 179 | 0.9682 | 0.7405 | 0.8264 | 0.7236 |

### 4.2 Checkpoint Terbaik Berdasarkan mAP@0.5

| Model | Epoch Terbaik (mAP@0.5) | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---:|---:|---:|---:|---:|
| YOLOv7 | 145 | 0.9253 | 0.8032 | 0.8422 | 0.6893 |
| YOLOv9 | 120 | 0.9700 | 0.7695 | 0.8470 | 0.7331 |

### 4.3 Ringkasan Komparatif
- Berdasarkan mAP@0.5 terbaik:
  - YOLOv9 (0.8470) unggul tipis terhadap YOLOv7 (0.8422), selisih +0.0048.
- Berdasarkan mAP@0.5:0.95 terbaik:
  - YOLOv9 (0.7331) unggul terhadap YOLOv7 (0.6893), selisih +0.0438.
- Berdasarkan performa akhir recall:
  - YOLOv7 (0.7850) lebih tinggi dibanding YOLOv9 (0.7405), selisih +0.0445.
- Berdasarkan ukuran model:
  - YOLOv7 jauh lebih ringan (~71.32 MB) dibanding YOLOv9 (~195.13 MB).

### 4.4 Alasan Pemilihan Metrik Evaluasi
- **Precision** digunakan untuk mengukur ketepatan prediksi positif model. Pada konteks antibiogram, precision tinggi penting agar sistem tidak menghasilkan terlalu banyak deteksi palsu yang dapat mengganggu interpretasi.
- **Recall** digunakan untuk mengukur kemampuan model menangkap objek yang benar-benar ada. Recall penting karena objek terlewat (false negative) dapat berdampak pada analisis klinis.
- **mAP@0.5** dipakai sebagai indikator utama keberhasilan deteksi pada ambang IoU yang umum digunakan, sehingga memudahkan perbandingan dengan banyak studi deteksi objek lain.
- **mAP@0.5:0.95** dipakai untuk mengukur kualitas lokalisasi secara lebih ketat dan menyeluruh. Metrik ini penting ketika presisi batas objek berpengaruh terhadap pengukuran zona inhibisi.
- Kombinasi keempat metrik tersebut memberi gambaran yang seimbang:
  - Precision/Recall menangkap trade-off salah deteksi vs objek terlewat.
  - mAP@0.5 menilai performa deteksi umum.
  - mAP@0.5:0.95 menilai robustitas lokalisasi pada berbagai tingkat ketatnya IoU.

## 5. Analisis dan Pembahasan

### 5.1 Tren Utama
- Kedua model menunjukkan konvergensi baik hingga akhir training 180 epoch.
- YOLOv9 cenderung memberikan precision lebih tinggi, dengan penguatan nyata pada mAP@0.5:0.95. Hal ini mengindikasikan bounding box yang lebih konsisten pada ambang IoU yang lebih ketat.
- YOLOv7 mempertahankan recall akhir lebih tinggi, yang relevan ketika prioritas aplikasi adalah mengurangi objek terlewat (false negative).

### 5.2 Implikasi untuk Aplikasi Antibiogram
- Jika target sistem adalah sensitivitas deteksi (lebih sedikit miss), YOLOv7 dapat menjadi kandidat kuat karena recall akhir lebih tinggi.
- Jika target sistem adalah kualitas lokalisasi dan kestabilan lintas IoU (misalnya untuk pengukuran zona inhibisi yang presisi), YOLOv9 lebih unggul.
- Trade-off praktis muncul pada kompleksitas deployment:
  - YOLOv9 berpotensi lebih akurat pada lokalisasi, namun dengan footprint model lebih besar.
  - YOLOv7 lebih efisien untuk skenario resource-constrained.

### 5.3 Validasi Visual
- Tersedia kurva PR/F1/P/R dan confusion matrix untuk kedua model.
- Tersedia hasil prediksi batch evaluasi pada YOLOv7 (`test_batch*_pred.jpg`) dan kurva evaluasi pada YOLOv9 (`runs/val/eval_yolov9_clean2`).
- Artefak ini mendukung konsistensi tren metrik numerik yang dilaporkan.

## 6. Ancaman Validitas
- Laporan berbasis satu split train/val (belum cross-validation/k-fold).
- Perbandingan belum memuat uji signifikansi statistik antar run (misal multiple seeds).
- Informasi class-wise AP numerik belum terdokumentasi eksplisit dalam file ringkasan final yang tersedia.
- Perbandingan kecepatan inferensi (latensi/FPS) belum diukur pada laporan ini.

## 7. Kesimpulan
- Kedua model layak untuk tugas deteksi objek antibiogram dengan performa tinggi pada mAP@0.5.
- YOLOv9 mencapai skor terbaik pada mAP@0.5 dan mAP@0.5:0.95, menunjukkan kualitas lokalisasi yang lebih baik.
- YOLOv7 memberikan recall akhir lebih tinggi dan ukuran model lebih kecil, sehingga menarik untuk deployment yang menuntut efisiensi.
- Pemilihan model akhir sebaiknya disesuaikan dengan prioritas sistem:
  - Prioritas lokalisasi presisi: YOLOv9
  - Prioritas efisiensi dan sensitivitas recall: YOLOv7

## 8. Rekomendasi Eksperimen Lanjutan (Format Paper)
1. Jalankan repeated runs (minimal 3 seeds) untuk setiap model dan laporkan mean±std.
2. Tambahkan evaluasi class-wise AP untuk dua kelas (ab disk vs inhibition zone).
3. Lakukan benchmark inferensi (FPS/latensi) pada device target deployment.
4. Uji ablation pada image size (416/512/640) dan augmentasi untuk melihat dampak terhadap mAP@0.5:0.95.
5. Sertakan analisis error kualitatif (false positive/false negative) berbasis contoh kasus klinis.

## 9. Lampiran Nilai Kunci

### 9.1 YOLOv7
- Final epoch metrics:
  - Precision: 0.9478
  - Recall: 0.7850
  - mAP@0.5: 0.8379
  - mAP@0.5:0.95: 0.6942
- Best mAP@0.5 checkpoint:
  - Epoch: 145
  - mAP@0.5: 0.8422

### 9.2 YOLOv9
- Final epoch metrics:
  - Precision: 0.9682
  - Recall: 0.7405
  - mAP@0.5: 0.82635
  - mAP@0.5:0.95: 0.72359
- Best mAP@0.5 checkpoint:
  - Epoch: 120
  - mAP@0.5: 0.84698


### Rekomendasi Selanjutnya
- label ground truth dengan hasil inference melenceng berapa MM 
- Cari Model Hough Transform(Lib. CV)
- Include latency di evaluasi model
- Try YoloV11
- coba tensorflow lite
- coba ngrok
- 