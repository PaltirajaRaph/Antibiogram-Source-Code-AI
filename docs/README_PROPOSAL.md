# Proposal BAB 3 - Mobile Application for Antibiotic Resistance Detection

## Ringkasan Proposal

Proposal ini menjelaskan rancangan sistem **deteksi zona hambat bakteri** dan **manajemen database** untuk aplikasi mobile deteksi resistensi antibiotik menggunakan metode Kirby-Bauer.

---

## Struktur Dokumen

### File Utama: `bab3_konten_object_detection.md`

**Isi Dokumen:**

#### 1. **Perbandingan 3 Metode Deteksi (Bagian 3.2)**
   - **Hough Circle Transform** (Metode Klasik)
     - Pseudocode implementasi
     - Kelebihan & keterbatasan
     - Target akurasi: 60-70%
   
   - **YOLOv7** (Deep Learning Baseline)
     - Pseudocode training & inferensi
     - Transfer learning approach
     - Target akurasi: 75-85% mAP@0.5
   
   - **YOLOv9-GELAN** (State-of-the-Art)
     - Pseudocode dengan PGI mechanism
     - Advanced training strategy
     - Target akurasi: 80-90% mAP@0.5

   - **Matriks Perbandingan**
     - Tabel komparasi lengkap (akurasi, kecepatan, ukuran model, dll)
     - Strategi evaluasi dan pemilihan metode final

#### 2. **Arsitektur Sistem (Bagian 3.3)**
   - Diagram aliran data
   - Penjelasan komponen detection pipeline
   - Interface dengan modul homografi (input)

#### 3. **Desain Konversi Model (Bagian 3.4.4)**
   - PyTorch → ONNX → TFLite
   - Post-training quantization (float32 → int8)
   - Target optimasi: 75% size reduction

#### 4. **Perhitungan Diameter (Bagian 3.4.5)**
   - Denormalisasi koordinat YOLO
   - Pixel-to-metric conversion
   - CLSI classification logic

#### 5. **Post-Processing (Bagian 3.4.6)**
   - Confidence filtering (threshold 0.25)
   - Non-Maximum Suppression (NMS)
   - Spatial validation (disc-zone pairing)

#### 6. **Desain Database (Bagian 3.7)** ⭐ BARU
   - **ERD Diagram:**
     - TEST_SESSIONS (metadata pengujian)
     - ZONE_DETECTIONS (hasil deteksi zona)
     - CLSI_BREAKPOINTS (tabel referensi standar)
   
   - **Schema SQL:**
     - Pseudocode inisialisasi database
     - Constraint & foreign keys
     - Indexes untuk performa query
   
   - **Query Patterns:**
     - Save hasil tes lengkap (dengan transaction)
     - Klasifikasi otomatis berdasarkan CLSI
     - Query tren resistensi untuk grafik
   
   - **Data Integrity:**
     - Validasi data sebelum insert
     - Transaction management
     - Rollback strategy

#### 7. **Integrasi Sistem (Bagian 3.8)** ⭐ BARU
   - **Interface dengan Homografi:**
     - Data contract: HomographyOutput structure
     - Validasi calibration ratio
     - Metadata handling
   
   - **Interface dengan Database:**
     - Data contract: DetectionResult structure
     - Validation before save
     - Error handling

#### 8. **Timeline Pengembangan (Bagian 3.9)** ⭐ BARU
   - Fase 1-8 (9 minggu total)
   - Checklist milestone per fase
   - Estimasi waktu realistis

---

## Cakupan Tanggung Jawab

**Anda (Circle Detection & Database Specialist):**
- ✅ Implementasi 3 metode deteksi (Hough, YOLOv7, YOLOv9)
- ✅ Evaluasi komparatif dan pemilihan metode terbaik
- ✅ Pengukuran diameter zona hambat
- ✅ Desain dan implementasi database SQLite
- ✅ Query patterns untuk CRUD operations
- ✅ Integrasi dengan modul homografi dan UI/UX

**Kolega 1 (Homografi Specialist):**
- ⚙️ Koreksi perspektif citra menggunakan transformasi homografi
- ⚙️ Kalibrasi pixel-to-metric ratio
- ⚙️ Pra-pemrosesan citra

**Kolega 2 (UI/UX & Mobile App Specialist):**
- 📱 Desain antarmuka aplikasi mobile
- 📱 Implementasi fitur kamera dan galeri
- 📱 Visualisasi hasil dan grafik tren
- 📱 Export laporan ke PDF/CSV

---

## Target Performance (Proposal)

| Metrik | Target |
|--------|--------|
| **Akurasi Deteksi** | > 80% (metode terpilih) |
| **Error Pengukuran (MAE)** | < 2 mm (CLSI tolerance) |
| **Kecepatan Inferensi** | < 5 detik per gambar |
| **Ukuran Model (TFLite)** | < 40 MB |
| **Classification Accuracy** | > 85% (R/I/S) |

---

## Metodologi Evaluasi

1. **Dataset:**
   - Training: 240-250 gambar (80%)
   - Validation: 60-50 gambar (20%)
   - Anotasi manual oleh 2 analis independen

2. **Metrik:**
   - **Detection:** Precision, Recall, F1-Score, mAP@0.5
   - **Measurement:** MAE, RMSE (dalam mm)
   - **Classification:** Confusion matrix untuk R/I/S

3. **Skenario Testing:**
   - Kondisi Ideal (pencahayaan baik, fokus tajam)
   - Kondisi Challenging (low light, blur, sudut miring)
   - Zona Non-Circular (bakteri dengan pola tidak teratur)

---

## Teknologi yang Direncanakan

### Deep Learning
- **Framework:** PyTorch 2.0+
- **Model:** YOLOv7, YOLOv9-GELAN-C
- **Optimasi:** TensorFlow Lite + Quantization (int8)

### Computer Vision
- **Library:** OpenCV 4.8+
- **Teknik:** Hough Circle Transform, Canny Edge Detection

### Database
- **Engine:** SQLite3
- **ORM:** SQL langsung (raw queries)
- **Backup:** Auto-backup lokal setiap hari

### Mobile Development
- **Platform:** Android/iOS
- **Framework:** Flutter/React Native (TBD)
- **Runtime:** TFLite Interpreter

---

## Catatan Penting

🔴 **Ini adalah PROPOSAL, bukan hasil final!**
- Semua pseudocode dan spesifikasi bersifat rencana
- Target performance berdasarkan studi literatur & benchmark
- Metodologi yang dipilih ditentukan setelah evaluasi empiris
- Timeline dapat disesuaikan berdasarkan hasil eksperimen

🔴 **Perbedaan dengan Dokumen Sebelumnya:**
- Dokumen sebelumnya fokus ke YOLOv9 saja
- Dokumen ini membandingkan 3 metode (Hough, YOLOv7, YOLOv9)
- Menambahkan bagian Database Design yang sebelumnya belum ada
- Menambahkan Interface Contract untuk integrasi antar modul
- Menambahkan Timeline pengembangan yang realistis

---

## Revisi dari Pembimbing

✅ **Sudah Diterapkan:**
1. Ditambahkan YOLOv7 dan Hough Transform di bagian 2.3.2
2. Pelatihan dan evaluasi model dipisah menjadi sub-bagian
3. Highlight "Model YOLOv9 hasil pelatihan awal" diganti dengan "Model hasil pelatihan terbaik" dalam konteks proposal

---

## Cara Menggunakan Dokumen Ini

1. **Untuk Presentasi Proposal:**
   - Fokus pada Bagian 3.2 (Perbandingan Metode)
   - Jelaskan ERD dan schema database (Bagian 3.7)
   - Tunjukkan timeline realistis (Bagian 3.9)

2. **Untuk Implementasi:**
   - Gunakan pseudocode sebagai blueprint
   - Sesuaikan parameter berdasarkan hasil eksperimen
   - Update dokumentasi dengan hasil aktual

3. **Untuk Laporan Akhir:**
   - Ganti "akan" menjadi "telah"
   - Tambahkan hasil eksperimen (tabel perbandingan aktual)
   - Masukkan screenshot dan grafik hasil

---

## Kontak

Jika ada pertanyaan tentang proposal ini, hubungi:
- **Circle Detection & Database:** [Nama Anda]
- **Homografi:** [Nama Kolega 1]
- **UI/UX:** [Nama Kolega 2]

---

**Terakhir Diupdate:** 22 Januari 2026  
**Status:** Draft Proposal untuk Review Pembimbing
