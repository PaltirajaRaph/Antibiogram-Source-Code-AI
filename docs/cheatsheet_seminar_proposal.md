# CHEATSHEET SEMINAR PROPOSAL TUGAS AKHIR
**Deteksi Zona Hambat Antibiogram - Circle Detection & Database**

---

## � GLOSSARY ISTILAH TEKNIS

| Istilah | Penjelasan Singkat |
|---------|--------------------|
| **One-stage detector** | Deteksi objek dalam 1 langkah (langsung prediksi class + lokasi). Contoh: YOLO |
| **Two-stage detector** | Deteksi objek dalam 2 langkah (cari region dulu, baru klasifikasi). Contoh: R-CNN |
| **mAP@0.5** | mean Average Precision dengan IoU threshold 0.5 - metrik akurasi deteksi objek |
| **IoU** | Intersection over Union - ukuran overlap antara box prediksi vs ground truth |
| **Precision** | TP/(TP+FP) - dari semua prediksi positif, berapa yang benar? |
| **Recall** | TP/(TP+FN) - dari semua objek real, berapa yang terdeteksi? |
| **F1-Score** | Harmonic mean dari Precision dan Recall (2×P×R)/(P+R) |
| **NMS** | Non-Maximum Suppression - hapus deteksi ganda yang overlap |
| **Transfer Learning** | Pakai model yang sudah dilatih dataset besar, fine-tune untuk task kita |
| **Quantization** | Kompres model dengan ubah Float32 → Int8 (ukuran lebih kecil) |
| **Forward Pass** | Proses jalankan data melalui network neural untuk dapat output |
| **Confidence Threshold** | Batas minimal kepercayaan prediksi (di bawah threshold = dibuang) |
| **Anchor Box** | Template ukuran box yang diprediksi YOLO untuk setiap grid cell |
| **Bounding Box** | Kotak pembatas yang mengelilingi objek terdeteksi (x, y, w, h) |
| **Ground Truth** | Data anotasi manual yang dianggap benar 100% (standar emas) |
| **MAE** | Mean Absolute Error - rata-rata selisih absolut prediksi vs actual |
| **GELAN** | Generalized Efficient Layer Aggregation Network - arsitektur YOLOv9 |
| **PGI** | Programmable Gradient Information - teknik menjaga gradient flow di YOLOv9 |
| **ONNX** | Open Neural Network Exchange - format universal model neural network |
| **TFLite** | TensorFlow Lite - format model untuk deployment mobile |
| **ACID** | Atomicity, Consistency, Isolation, Durability - jaminan reliabilitas database |
| **Hough Transform** | Algoritma klasik computer vision untuk deteksi shape (lingkaran, garis) pakai voting mechanism |
| **Accumulator** | Array counter untuk voting di Hough Transform (cell dengan vote terbanyak = kandidat shape) |
| **Parameter Space** | Ruang matematis (r, x, y) tempat voting dilakukan di Hough Circle Transform |

---

## �📋 QUICK REFERENCE (Jawaban 30 Detik)

| Pertanyaan | Jawaban Singkat |
|------------|-----------------|
| **Kenapa YOLO?** | One-stage detector, balance speed + accuracy, cocok mobile, bisa klasifikasi 2 class sekaligus |
| **Target akurasi?** | YOLOv9: 80-90% mAP@0.5, YOLOv7: 75-85%, Hough: 60-70% |
| **Big O complexity?** | O(N) untuk forward pass (N=grid×anchors), O(M²) untuk NMS tapi M kecil |
| **Rumusan masalah?** | Pengukuran manual lambat + subjektif, butuh sistem otomatis akurat untuk mobile |
| **Evaluasi metrik?** | mAP@0.5, Precision, Recall, MAE diameter <2mm, Inference time <400ms |
| **Kenapa SQLite?** | Serverless, lightweight, perfect untuk mobile, ACID compliant |
| **Dataset size?** | 345 images (276 train, 69 validation), 2 classes |
| **Training time?** | YOLOv7: 6-8 jam, YOLOv9: 8-12 jam (dengan GPU) |

---

## 🎯 KATEGORI 1: MODEL & ALGORITMA

### Q1: Kenapa pilih YOLO? Kenapa nggak pakai metode lain?

**Jawaban Ringkas:**
Kita pilih YOLO karena YOLO itu **one-stage detector** (deteksi + klasifikasi sekaligus dalam 1 langkah) yang bisa balance antara kecepatan dan akurasi. Kalau dibanding **two-stage detector** kayak Faster R-CNN (harus region proposal dulu baru klasifikasi - 2 langkah), YOLO lebih cepat karena deteksi dan klasifikasi dilakukan sekaligus dalam satu **forward pass** (1x jalan data lewat network). Cocok buat aplikasi mobile kita yang harus real-time.

**Jawaban Detail:**
YOLO punya beberapa keunggulan:
1. **Bisa klasifikasi 2 kelas sekaligus** (cakram antibiotik dan zona hambat) - kalau pakai Hough Circle cuma bisa deteksi lingkaran tanpa bisa bedain mana cakram mana zona
2. **Robust terhadap variasi** - pencahayaan beda, background beda, zona yang nggak sempurna lingkaran tetap bisa dideteksi
3. **Ekosistem mature** - dokumentasi lengkap, banyak pretrained weights, komunitas besar

---

### Q2: Apa bedanya YOLOv7 dengan YOLOv9?

**Jawaban:**
YOLOv9 punya dua fitur utama yang lebih bagus:

1. **GELAN Architecture** (Generalized Efficient Layer Aggregation Network) - arsitektur baru yang lebih efisien dalam menggabungkan fitur dari berbagai layer. Analogi: kayak ngambil info dari berbagai "mata" dengan resolusi beda, terus digabung jadi 1 kesimpulan yang lebih akurat. Jadi deteksi objek kecil kayak cakram antibiotik (diameter 6-8mm) jadi lebih akurat.

2. **Programmable Gradient Information (PGI)** - mekanisme untuk menjaga informasi gradient (sinyal untuk update bobot) selama training tetap utuh, jadi ngurangin loss of information. Analogi: kayak telepon rusak (info hilang di tengah jalan), PGI pastikan pesan tetap utuh sampai akhir. Hasilnya model lebih stabil, nggak gampang overfitting (hafalan dataset tanpa paham pola umum).

Dari benchmark di paper YOLOv9, mereka claim peningkatan akurasi sekitar 5-10% dibanding YOLOv7 dengan parameter yang hampir sama.

---

### Q3: Jelaskan kompleksitas algoritma YOLO! Berapa Big O-nya?

**Jawaban Detail:**

**1. Inference (Detection):**
- Kompleksitas: **O(N)** di mana N = jumlah grid cell × jumlah anchor box
  - **Grid cell**: kotak-kotak hasil bagi image (seperti papan catur)
  - **Anchor box**: template ukuran box yang diprediksi (misal: kecil, sedang, besar)
- Contoh: kalau image dibagi jadi grid 13×13, dengan 3 anchor box per cell
  - N = 13 × 13 × 3 = 507 predictions
  - Semua prediction ini di-proses dalam **satu forward pass** (sekali jalan data lewat network - makanya disebut 'You Only Look Once')

**2. Non-Maximum Suppression (NMS):**
- Setelah dapat predictions, kita filter pakai **NMS** (hapus deteksi ganda yang overlap)
  - Analogi: 5 orang lihat 1 mobil, tapi report 5 mobil berbeda → NMS gabungkan jadi 1 mobil
- Worst case: **O(M²)** di mana M = jumlah deteksi (harus compare semua pair)
- Tapi dalam praktik, karena kita pakai **confidence threshold** (batas minimal kepercayaan), M jadi kecil
- Contoh: dari 507 predictions, yang confidence > 0.25 mungkin cuma ~20-30
  - Jadi O(30²) = O(900) operasi, masih very fast

**3. Total Kompleksitas:**
- **Spatial complexity:** O(W × H × C) untuk input image (Width × Height × Channels)
- **Temporal complexity:** O(N) untuk forward pass + O(M²) untuk NMS
- Tapi karena M << N, overall masih **linear terhadap input size**

**Kenapa efisien?**
- **Single forward pass** (bukan iteratif per region kayak R-CNN)
- **Fully convolutional** (nggak ada fully connected layer yang boros)
- **Parallel processing** (semua grid cell di-proses bersamaan di GPU)

**Jawaban Sederhana:**
Kompleksitas YOLO itu **O(N)** untuk inference, di mana N itu jumlah grid cell × anchor box. Jadi kalau image dibagi 13×13 grid, kita cuma perlu proses sekitar 500-an predictions dalam satu kali forward pass. Makanya cepat dan cocok buat real-time.

---

### Q4: Bagaimana cara kerja YOLO secara teknis?

**Jawaban:**
YOLO bekerja dalam 3 tahap:

**1. Grid Division:**
- Input image dibagi jadi grid (misalnya 13×13 atau 19×19)
- Setiap grid cell bertanggung jawab mendeteksi objek yang pusatnya ada di cell tersebut

**2. Bounding Box Prediction:**
- Setiap cell memprediksi beberapa bounding box (biasanya 3-5)
- Tiap box punya 5 nilai: (x, y, w, h, confidence)
  - x, y = koordinat center
  - w, h = width, height
  - confidence = seberapa yakin ada objek di situ

**3. Class Prediction:**
- Setiap cell juga prediksi probability untuk tiap class
- Di kasus kita: [prob_ab_disk, prob_inhibition_zone]

**Output akhir:**
- Shape: [grid_size, grid_size, num_anchors, (5 + num_classes)]
- Contoh: [13, 13, 3, 7] untuk 2 classes
- Lalu di-filter pakai confidence threshold dan NMS

---

### Q5: Apa itu Hough Circle Transform? Bagaimana cara kerjanya?

**Jawaban:**
Hough Circle Transform itu algoritma **klasik computer vision** (bukan AI/deep learning) untuk deteksi lingkaran dalam gambar. Metode ini pakai **voting mechanism** (pemungutan suara).

**Cara Kerja (Step-by-step):**

**1. Edge Detection:**
- Pertama, gambar diubah jadi edge map (cari tepi objek) pakai Canny edge detector
- Hasilnya: gambar hitam-putih yang cuma nunjukin garis tepi

**2. Voting Process (Inti Hough Transform):**
- Untuk setiap piksel edge, sistem "vote" untuk semua kemungkinan lingkaran yang bisa melewati piksel itu
- **Parameter space**: (x_center, y_center, radius) - 3 dimensi
- Setiap piksel edge vote untuk banyak kombinasi (x, y, r)
- Votes disimpan di **accumulator array** (kayak kotak suara)

**Analogi Voting:**
```
Bayangkan ada 100 orang ditanya: "Di mana pusat lingkaran?"
- 70 orang jawab: "Di koordinat (100, 150) dengan radius 30"
- 15 orang jawab: "Di koordinat (200, 180) dengan radius 25"
- 15 orang sisanya jawab random

→ Yang dapat vote terbanyak (70 votes) = kandidat lingkaran terkuat!
```

**3. Peak Detection:**
- Cari cell di accumulator dengan votes terbanyak (peak)
- Setiap peak = 1 lingkaran terdeteksi
- Apply threshold: minimal vote ≥ N untuk dianggap valid

**Formula Matematika:**
```
Untuk setiap edge pixel (x, y):
  For radius r in [r_min, r_max]:
    For angle θ in [0, 360°]:
      x_center = x - r × cos(θ)
      y_center = y - r × sin(θ)
      accumulator[x_center, y_center, r] += 1
```

**Kelebihan Hough Transform:**
- ✅ **Nggak perlu training** (deterministik, langsung jalan)
- ✅ **Ringan** (komputasi sederhana, nggak butuh GPU)
- ✅ **Cepat** (~50ms per image)
- ✅ **Robust terhadap noise** kecil (karena voting)

**Kekurangan Hough Transform:**
- ❌ **Sensitif terhadap parameter** (harus tuning threshold, r_min, r_max manual)
- ❌ **Nggak bisa klasifikasi** (cuma deteksi lingkaran, nggak bisa bedain cakram vs zona)
- ❌ **Gagal untuk shape non-circular** (zona hambat sering nggak sempurna bulat)
- ❌ **Memory intensive** untuk 3D accumulator (x, y, r)

**Perbandingan Hough vs YOLO:**

| Aspek | Hough Circle Transform | YOLO |
|-------|------------------------|------|
| **Paradigma** | Rule-based (voting) | Learning-based (neural network) |
| **Training** | Tidak perlu | Perlu dataset + GPU (8-12 jam) |
| **Klasifikasi** | Tidak bisa (cuma deteksi) | Bisa (2 class: disk + zone) |
| **Akurasi** | 60-70% (zona perfect) | 80-90% (robust) |
| **Speed** | Sangat cepat (~50ms) | Sedang (~300-400ms) |
| **Robustness** | Rendah (butuh perfect circle) | Tinggi (handle variasi) |

**Kenapa tetap kita pakai sebagai baseline?**
- Untuk **benchmark comparison**: lihat seberapa jauh deep learning lebih bagus dari classical method
- Sebagai **fallback option**: kalau YOLO gagal atau terlalu berat untuk device tertentu
- **Academic rigor**: proposal harus compare multiple approaches

**Contoh Parameter Tuning:**
```python
# Pseudo-code Hough Circle di proposal kita
circles = cv2.HoughCircles(
    image_gray,
    method=cv2.HOUGH_GRADIENT,
    dp=1,              # Resolution ratio
    minDist=20,        # Jarak minimal antar lingkaran
    param1=50,         # Canny edge threshold
    param2=30,         # Accumulator threshold (vote minimal)
    minRadius=5,       # Radius minimal (cakram kecil)
    maxRadius=100      # Radius maksimal (zona besar)
)
```

**Challenge dalam Implementasi:**
- Kalau `param2` terlalu tinggi → miss detection (banyak zona nggak kedeteksi)
- Kalau `param2` terlalu rendah → false positive (deteksi noise jadi lingkaran)
- Harus trial-and-error untuk setiap kondisi pencahayaan berbeda

---

## 📊 KATEGORI 2: EVALUASI & METRIK

### Q5: Bagaimana cara evaluasi performa model?

**Jawaban:**
Kita pakai beberapa metrik standar untuk object detection:

**1. mAP@0.5 (mean Average Precision):**
- Metrik utama untuk object detection (rata-rata precision untuk semua class)
- **IoU** (Intersection over Union) threshold 0.5 artinya: 
  - IoU = (Area Overlap) / (Area Union) - ukuran seberapa pas box prediksi vs ground truth
  - Threshold 0.5 = overlap minimal 50% dianggap benar
  - Analogi: kalau box prediksi vs actual overlap 70% → dianggap benar (TP)
- Target kita: mAP@0.5 > 80% (excellent), >70% (good)

**2. Precision & Recall:**
- **Precision** = TP / (TP + FP) → dari semua yang kita predict positif, berapa yang beneran positif?
  - TP (True Positive) = deteksi benar
  - FP (False Positive) = deteksi salah (nggak ada objek tapi kita bilang ada)
- **Recall** = TP / (TP + FN) → dari semua objek yang real ada, berapa yang berhasil kita deteksi?
  - FN (False Negative) = miss detection (ada objek tapi kita nggak deteksi)
- Analogi Precision: "Dari 10 tembakan kita, berapa yang kena target?" (akurasi)
- Analogi Recall: "Dari 10 target, berapa yang berhasil kita tembak?" (kelengkapan)
- Target: keduanya > 80%

**3. F1-Score:**
- F1 = 2 × (Precision × Recall) / (Precision + Recall)
- Harmonic mean dari precision dan recall

**4. Inference Time:**
- Kecepatan deteksi per image (target: <400ms di mobile)
- Penting untuk aplikasi real-time

**5. Confusion Matrix:**
- Untuk lihat apakah model sering salah klasifikasi ab_disk jadi zone atau sebaliknya

---

### Q6: Berapa target akurasi yang realistis? Kenapa angka itu?

**Jawaban:**

| Metode | Target mAP@0.5 | Alasan |
|--------|----------------|---------|
| **Hough Circle** | 60-70% | Metode klasik, baseline, nggak robust ke zona non-circular |
| **YOLOv7** | 75-85% | Baseline deep learning, benchmark dari paper YOLOv7 |
| **YOLOv9** | 80-90% | State-of-the-art, paper claim 5-10% improvement |

**Kenapa realistis?**
1. Dataset kita lumayan (276 train + 69 val images)
2. Pakai transfer learning dari COCO pretrained weights
3. Domain spesifik (zona hambat punya pattern yang konsisten)
4. Referensi dari paper serupa untuk medical imaging object detection

**Batas minimal acceptable: mAP@0.5 > 70%**
- Di bawah itu, sistem nggak reliable untuk clinical use

---

### Q7: Bagaimana validasi bahwa model benar-benar bagus?

**Jawaban:**
Kita punya 3 layer validasi:

**1. Cross-validation dengan Ground Truth:**
- **Ground truth**: data referensi yang dianggap 100% benar (pengukuran manual oleh 2 analis mikrobiologi independen dengan kaliper digital)
- Compare diameter yang diukur manual vs hasil model
- Metric: **MAE** (Mean Absolute Error = rata-rata selisih absolut) harus < 2.0 mm (standar CLSI)
  - Contoh: jika 5 zona diukur manual [10, 15, 20, 25, 30] mm, model prediksi [11, 14, 21, 24, 29] mm
  - MAE = (|10-11| + |15-14| + |20-21| + |25-24| + |30-29|) / 5 = 1.0 mm ✓ (acceptable)

**2. Skenario Testing yang Varied:**
- **Test A - Kondisi Ideal:** Pencahayaan bagus, fokus tajam
- **Test B - Kondisi Challenging:** Pencahayaan kurang, sedikit blur
- **Test C - Edge Cases:** Zona nggak sempurna lingkaran, overlap zones

**3. Clinical Accuracy:**
- Yang paling penting: apakah klasifikasi R/I/S-nya benar?
- Confusion matrix antara klasifikasi manual vs otomatis
- Target: >90% agreement untuk high-stakes classification (Resistant vs Susceptible)

---

## 🎯 KATEGORI 3: RUMUSAN MASALAH & TUJUAN

### Q8: Apa rumusan masalah penelitian ini?

**Jawaban:**

**1. Masalah Utama (Main Problem):**
Pengukuran zona hambat antibiotik secara manual menggunakan kaliper/jangka sorong itu **lambat, subjektif, dan prone to human error**. Variabilitas antar-analis bisa mencapai ±2-3mm, padahal selisih 1-2mm bisa mengubah klasifikasi resistensi.

**2. Sub-masalah (Teknis):**
- Bagaimana mendeteksi objek kecil (cakram 6-8mm) dan besar (zona 10-40mm) secara akurat dalam satu image?
- Metode mana yang paling optimal untuk deployment mobile: classical CV (Hough) atau deep learning (YOLO)?
- Bagaimana menjaga akurasi saat model dikonversi ke format mobile (TFLite)?

**3. Masalah Integrasi:**
- Bagaimana menyimpan dan mengelola data hasil deteksi untuk traceability?
- Bagaimana integrasi dengan modul homography (kolega 1) dan UI/UX (kolega 2)?

---

### Q9: Apa tujuan dan manfaat penelitian ini?

**Jawaban:**

**Tujuan:**
1. **Membandingkan** 3 metode deteksi (Hough, YOLOv7, YOLOv9) untuk menemukan yang optimal
2. **Mengembangkan** sistem deteksi zona hambat otomatis dengan akurasi >80%
3. **Mengimplementasikan** database SQLite untuk penyimpanan hasil uji dan traceability
4. **Mengintegrasikan** sistem deteksi dengan modul homography dan UI dalam satu aplikasi mobile

**Manfaat:**
1. **Akademik:** Kontribusi riset di medical imaging + mobile deployment deep learning
2. **Praktis:** Mempercepat proses AST dari ~15 menit manual jadi ~1-2 menit otomatis
3. **Klinis:** Mengurangi variabilitas antar-analis, meningkatkan konsistensi diagnosis
4. **Sosial:** Supporting AMR (Antimicrobial Resistance) surveillance di Indonesia

---

## 💻 KATEGORI 4: IMPLEMENTASI & TEKNIS

### Q10: Bagaimana proses training model? Dataset dari mana?

**Jawaban:**

**Dataset:**
- Total: 345 images (276 train, 69 validation)
- Format: Pascal VOC XML annotations
- 2 classes: ab_disk dan inhibition_zone
- Sumber: [sesuaikan - dari rumah sakit, lab kampus, atau public dataset]

**Training Process:**
1. **Data Preparation:**
   - Konversi VOC format ke YOLO format (normalized coordinates)
   - Split 80/20 train-validation
   - Apply augmentation: mosaic, flip, rotation

2. **Transfer Learning:**
   - **Transfer learning**: pakai model yang sudah dilatih dataset besar (COCO - 80 class, 330K images), lalu fine-tune untuk task kita
   - Analogi: lulusan kedokteran umum (COCO) lalu spesialisasi mikrobiologi (antibiogram) - nggak perlu belajar dari nol
   - Start dari pretrained weights (bobot yang sudah pintar deteksi objek umum)
   - Fine-tune untuk domain antibiogram kita (cakram + zona hambat)
   - Epochs: 150-200 (1 epoch = 1x model lihat semua data training)
   - Learning rate: 0.001 dengan warmup (mulai pelan lalu naik, biar stabil)

3. **Hardware:**
   - Training pakai GPU (estimasi 8-12 jam untuk YOLOv9)
   - Local machine atau Google Colab

4. **Validation:**
   - Monitor loss curves (box_loss, class_loss, object_loss)
   - Early stopping kalau validation loss nggak turun lagi

---

### Q11: Bagaimana konversi model ke mobile? Apa tantangannya?

**Jawaban:**

**Pipeline Konversi:**
```
PyTorch (.pt) → ONNX → TensorFlow → TFLite (Quantized)
```

**1. Export ke ONNX:**
- Format universal yang bisa jadi jembatan antar framework
- Ukuran lebih kecil dari PyTorch checkpoint

**2. Convert ke TFLite:**
- **TFLite** (TensorFlow Lite) = format khusus untuk mobile (Android/iOS), optimized untuk CPU/RAM terbatas
- Apply **post-training quantization**: Float32 → Int8
  - Float32: setiap angka pakai 32 bit (4 bytes) - presisi tinggi
  - Int8: setiap angka pakai 8 bit (1 byte) - presisi lebih rendah tapi 4x lebih kecil
  - Analogi: foto resolusi 4K → compress jadi 1080p (ukuran kecil, quality sedikit turun)
- Rasio kompresi: 4:1 (ukuran jadi 1/4 dari original: 150 MB → 37 MB)

**Tantangan:**
1. **Accuracy Degradation:**
   - Quantization bisa bikin akurasi turun 1-3%
   - Solusi: Careful calibration dengan representative dataset

2. **Ukuran Model:**
   - Original: ~140-150 MB
   - Target setelah quantized: ~35-40 MB
   - Harus balance antara size vs accuracy

3. **Inference Speed:**
   - Mobile CPU lebih lambat dari GPU desktop
   - Target: <400ms per image di mobile
   - Solusi: Model optimization, reduce input size kalau perlu

---

### Q12: Bagaimana sistem database-nya? Kenapa SQLite?

**Jawaban:**

**Pilih SQLite karena:**
1. **Serverless:** Nggak perlu setup server terpisah, database embedded di app (file .db langsung di HP)
2. **Lightweight:** Perfect untuk mobile, file-based (database = 1 file, bisa dicopy-paste)
3. **Zero Configuration:** Tinggal pakai, nggak perlu install daemon atau service terpisah
4. **ACID Compliant:** Reliable untuk data medis yang critical
   - **A**tomicity: Transaksi all-or-nothing (sukses semua atau gagal semua)
   - **C**onsistency: Data selalu konsisten (nggak ada data setengah-setengah)
   - **I**solation: Transaksi A nggak ganggu transaksi B
   - **D**urability: Data yang sudah di-commit nggak hilang meski app crash

**Schema Database:**
Kita punya 3 tabel utama:

1. **TEST_SESSIONS:**
   - Menyimpan metadata test (tanggal, patient_id, bakteri)
   - Primary key: session_id

2. **ZONE_DETECTIONS:**
   - Menyimpan hasil deteksi (diameter, koordinat, confidence)
   - Foreign key ke TEST_SESSIONS

3. **CLSI_BREAKPOINTS:**
   - Tabel referensi standar CLSI
   - Untuk klasifikasi R/I/S

**Data Flow:**
```
Deteksi → Klasifikasi CLSI → Insert ke DB → Generate Report
```

**Traceability:**
- Setiap test punya unique ID
- Bisa trace: kapan ditest, pakai model versi berapa, hasilnya apa
- Penting untuk audit trail di clinical setting

---

## 🔧 KATEGORI 5: PERTANYAAN TRICKY

### Q13: Kalau YOLO gagal/akurasinya rendah, apa backup plan-nya?

**Jawaban:**
Kita punya strategi fallback:

**1. Ensemble Method:**
- Combine YOLOv7 + YOLOv9
- Voting mechanism: kalau kedua model agree → high confidence
- Kalau disagree → flag untuk manual review

**2. Hybrid Approach:**
- Pakai YOLO untuk initial detection
- Refinement pakai classical CV (contour detection, circle fitting)
- Combine kelebihan deep learning + traditional method

**3. Fall back ke Hough Circle:**
- Kalau deep learning model nggak feasible (size/speed issue)
- Hough Circle dengan enhancement:
  - Adaptive thresholding
  - Multiple parameter combinations
  - Median filtering untuk noise reduction

**4. Manual Override:**
- UI harus kasih option untuk user adjust/reject hasil
- Critical safety mechanism untuk medical application

---

### Q14: Bagaimana handling zona yang overlap atau terlalu dekat?

**Jawaban:**

**Teknik yang dipakai:**

**1. Non-Maximum Suppression (NMS):**
- Filter bounding box yang overlap > threshold (biasanya 0.45)
- Pilih box dengan confidence tertinggi
- Built-in di YOLO post-processing

**2. Distance-based Filtering:**
```python
if distance_between_centers < (radius1 + radius2):
    # Zona kemungkinan overlap
    # Pilih yang confidence lebih tinggi
    # Atau flag untuk manual review
```

**3. Soft-NMS (Alternative):**
- Bukan delete box yang overlap, tapi reduce confidence-nya
- Lebih gentle, nggak kehilangan deteksi yang valid

**4. Multi-scale Detection:**
- YOLO deteksi di berbagai scale
- Zona besar dan kecil bisa dideteksi terpisah
- FPN (Feature Pyramid Network) di YOLO membantu ini

---

### Q15: Apa limitasi sistem ini? Scope apa yang TIDAK dikerjakan?

**Jawaban (PENTING - tunjukkan awareness):**

**Limitasi yang kita acknowledge:**

**1. Scope Terbatas:**
- Kita HANYA handle circle detection + database
- Homography correction → Kolega 1
- UI/UX design → Kolega 2
- Kita fokus di komponen kita aja

**2. Keterbatasan Teknis:**
- **Dataset size:** 345 images, idealnya 1000+ untuk production (makin banyak data, makin general modelnya)
- **Generalization:** Model trained untuk cawan petri standar (90mm), belum test untuk size lain
  - Generalization = kemampuan model perform di data baru yang belum pernah dilihat
  - Risk: **overfitting** (hafalan dataset, nggak paham pola umum) kalau dataset terlalu kecil
- **Single bacteria:** Belum handle mixed culture (2 bakteri dalam 1 plate)

**3. Asumsi yang Dibuat:**
- Asumsi input image sudah hasil homography (perspective corrected)
- Asumsi pencahayaan reasonable (bukan terlalu gelap/terang)
- Asumsi zona hambat ada (bukan semua resistant)

**4. Not Production-Ready (Yet):**
- Ini masih proposal/prototype level
- Belum ada FDA/regulatory approval
- Belum ada extensive clinical validation
- Harus ada human-in-the-loop untuk critical decisions

**Future Work:**
- Expand dataset
- Multi-bakteri detection
- Integration dengan LIMS (Laboratory Information Management System)
- Cloud-based model update mechanism

---

## 📚 KATEGORI 6: METODOLOGI PENELITIAN

### Q16: Bagaimana metodologi riset yang digunakan?

**Jawaban:**
Metodologi kita mengikuti **Design Science Research** dengan tahapan:

**1. Problem Identification (2 minggu):**
- Literature review
- Interview dengan analis mikrobiologi
- Identifikasi pain points

**2. Objectives Definition (1 minggu):**
- Define requirements (akurasi, speed, usability)
- Set success criteria

**3. Design & Development (5 minggu):**
- Week 1-2: Dataset preparation + annotation
- Week 3-4: Model training (Hough, YOLOv7, YOLOv9)
- Week 5: Database design + integration

**4. Demonstration (1 minggu):**
- Proof of concept
- Prototype testing

**5. Evaluation (1 minggu):**
- Benchmark 3 methods
- Statistical analysis
- Clinical validation

**6. Communication:**
- Documentation
- Thesis writing

---

## 🎤 TIPS MENJAWAB SAAT SEMINAR

### ✅ DO's (Lakukan):

1. **Jangan panik kalau nggak tahu:**
   - "Itu menarik, belum kita explore. Bisa jadi future work."
   - "Di scope proposal kita fokus di X, tapi Y bisa jadi enhancement."

2. **Redirect ke scope:**
   - "Bagian itu ditangani kolega saya yang fokus di [homography/UI]"
   - "Kita fokus di detection + database sesuai pembagian tugas"

3. **Gunakan data konkret:**
   - ✅ "target 80% mAP@0.5"
   - ❌ "cukup akurat"
   - ✅ "<400ms per image"
   - ❌ "cepat"

4. **Acknowledge limitations:**
   - Tunjukkan kamu aware apa yang belum dikerjakan
   - Ini bukan kelemahan, ini scope management

5. **Siapkan backup slide:**
   - Confusion matrix
   - Training curves
   - Architecture diagram
   - Sample detection results

### ❌ DON'Ts (Hindari):

1. ❌ Bilang "nggak tahu" langsung → coba bridge ke yang kamu tahu
2. ❌ Debat sama penguji → acknowledge dulu, explain dengan sopan
3. ❌ Jawaban terlalu panjang → ringkas, to the point
4. ❌ Ngaku-ngaku udah implementasi → jujur ini masih proposal
5. ❌ Blame kolega → teamwork, not finger-pointing

---

## 📝 FORMULA JAWABAN AMAN

```
[ACKNOWLEDGE] → [EXPLAIN] → [RELATE TO SCOPE]

Contoh:
Q: "Kenapa nggak pakai Faster R-CNN?"

A: [ACKNOWLEDGE] "Itu pertanyaan bagus, Faster R-CNN memang akurat."
   [EXPLAIN] "Tapi trade-off-nya adalah kecepatan. Faster R-CNN 
             adalah two-stage detector yang lebih lambat karena
             harus region proposal dulu baru klasifikasi."
   [RELATE] "Karena target deployment kita mobile dan harus
            real-time, kita pilih YOLO yang single-stage
            dan lebih balance antara speed dan accuracy."
```

---

## 🔢 ANGKA-ANGKA PENTING YANG HARUS DIHAPAL

| Item | Nilai | Konteks |
|------|-------|---------|
| **Dataset total** | 345 images | 276 train, 69 val |
| **Classes** | 2 | ab_disk (0), inhibition_zone (1) |
| **Target mAP@0.5** | >80% | Excellent threshold |
| **Minimal acceptable mAP** | >70% | Clinical reliability |
| **MAE diameter** | <2.0 mm | CLSI standard |
| **Inference time target** | <400 ms | Mobile real-time |
| **Model size (original)** | ~140-150 MB | PyTorch checkpoint |
| **Model size (optimized)** | ~35-40 MB | TFLite quantized (4x reduction) |
| **Training epochs** | 150-200 | YOLOv9 |
| **Learning rate** | 0.001 | With warmup |
| **Batch size** | 8 | For training |
| **Input image size** | 640×640 | YOLO standard |
| **Confidence threshold** | ≥0.25 | Post-processing |
| **IoU threshold (NMS)** | 0.45 | Overlap filtering |
| **Petri dish diameter** | 90 mm | Reference for calibration |
| **Ab disc diameter** | 6-8 mm | Small object |
| **Zone diameter range** | 6-50 mm | CLSI valid range |
| **Rounding precision** | 0.5 mm | CLSI standard |
| **Training time (YOLOv7)** | 6-8 hours | With GPU |
| **Training time (YOLOv9)** | 8-12 hours | With GPU |

---

## 🗣️ KALIMAT PEMBUKA & PENUTUP

### Pembuka (Saat Giliran Anda):
> "Baik, terima kasih. Saya akan menjelaskan bagian circle detection dan database yang menjadi tanggung jawab saya dalam sistem ini. Sistem kita bertujuan untuk mengotomasi pengukuran zona hambat antibiotik yang selama ini dilakukan manual."

### Penutup (Sebelum Serah ke Teman):
> "Jadi kesimpulannya, dari sisi detection kita akan membandingkan 3 metode untuk menemukan yang optimal, dan dari sisi database kita akan menggunakan SQLite untuk traceability yang reliable. Selanjutnya saya serahkan kepada [nama teman] untuk menjelaskan bagian [topik teman]. Terima kasih."

### Saat Ditanya:
> "Terima kasih atas pertanyaannya, Pak/Bu. [jawaban]. Apakah sudah cukup jelas atau ada yang perlu saya jelaskan lebih detail?"

---

## 🎯 KATA KUNCI YANG SERING MUNCUL

**Defensive phrases:**
- "Sesuai scope proposal..."
- "Berdasarkan literatur..."
- "Target kami adalah..."
- "Akan kami evaluasi di tahap implementasi..."
- "Itu bisa jadi future enhancement..."

**Confidence phrases:**
- "Kami yakin bahwa..."
- "Berdasarkan benchmark..."
- "Studi literatur menunjukkan..."
- "Validasi akan dilakukan dengan..."

**Collaboration phrases:**
- "Kolega saya yang handle..."
- "Terintegrasi dengan modul..."
- "Kami koordinasi untuk..."

---

## 📖 REFERENSI KUNCI (Jaga-jaga)

1. **CLSI M100-S33 (2023)** - Standar interpretasi zona hambat
2. **YOLOv9 Paper (2024)** - GELAN + PGI architecture
3. **YOLOv7 Paper (2022)** - Baseline comparison
4. **WHO AMR Report (2025)** - Justifikasi urgensi
5. **The Lancet AMR Study** - Global burden projection

---

## 🚀 GOOD LUCK!

**Remember:**
- Percaya diri tapi tetap humble
- Jujur tentang scope dan limitations
- Data-driven dalam setiap klaim
- Teamwork makes the dream work

**Final check sebelum presentasi:**
- [ ] Sudah hapal angka-angka penting
- [ ] Sudah baca ulang proposal BAB 3
- [ ] Sudah siapkan backup slide
- [ ] Sudah koordinasi dengan tim tentang bagian masing-masing
- [ ] Sudah test koneksi Zoom + sharing screen
- [ ] Sudah siap mental untuk pertanyaan surprise

---

**Created:** January 26, 2026  
**For:** Seminar Proposal Tugas Akhir  
**Topic:** Deteksi Zona Hambat Antibiogram dengan YOLO & Database Design
