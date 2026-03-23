# Outline Presentasi: Deteksi Antibiogram dengan YOLOv7

## 1. Latar Belakang Masalah
- Antibiogram: mengukur sensitivitas bakteri terhadap antibiotik melalui diameter zona hambat.
- Tantangan manual: subjektif, memakan waktu, risiko kesalahan pencatatan.
- Tujuan: Otomatisasi deteksi disk antibiotik & zona inhibisi dari citra piring agar.

## 2. Dataset
- Format awal: Pascal VOC (XML + JPG).
- Objek: 2 kelas (ab disk, inhibition zone).
- Tantangan: variasi ukuran zona, pencahayaan, tumpang tindih objek.
- Konversi: VOC → YOLO (normalisasi cx, cy, w, h).
- Split: 80% train / 20% val.

## 3. Pipeline Teknis
1. Eksplorasi: statistik ukuran gambar & distribusi objek.
2. Visualisasi ground truth (cek anotasi asli VOC).
3. Konversi anotasi ke YOLO format + pembuatan struktur folder.
4. Verifikasi konversi dengan overlay bounding box hasil normalisasi.
5. Pembuatan dataset YAML (path absolut untuk stabilitas di Windows).
6. Training YOLOv7 (debug run singkat dulu).
7. Analisis log & fallback training (CPU minimal) jika gagal.

## 4. Model & Konfigurasi
- Basis: YOLOv7 pretrained (`yolov7.pt`) atau scratch dengan `--cfg`.
- Gambar: 640x640 (resize otomatis oleh loader).
- Batch (awal debug): 8 → disesuaikan dengan VRAM (GPU T500 ~4GB).
- Epoch debug: 5 sebelum scale ke target (misal 100).
- Hyperparams: `hyp.scratch.p5.yaml` (default YOLOv7) → bisa di-tuning.

## 5. Tantangan & Solusi
| Tantangan | Dampak | Solusi |
|-----------|--------|--------|
| Error "Dataset not found" | Training gagal | Gunakan path absolut di YAML |
| Spaces di path Windows | Resolusi relatif kacau | Validasi & cetak path; hindari path relatif |
| Assertion saat scratch | Proses berhenti | Tambah `--cfg` + kosongkan `--weights` |
| Potensi label rusak | Dataloader crash diam-diam | Validasi format & range label (0–1, w/h ≠ 0) |
| Keterbatasan VRAM | OOM saat batch besar | Mulai batch kecil (8), naik bertahap |

## 6. Validasi Awal
- Visual check: bounding box konsisten antara VOC dan YOLO.
- Label audit: semua baris terdiri dari 5 token, nilai ter-normalisasi.
- Hitung jumlah gambar train/val untuk mendeteksi kehilangan file.

## 7. Rencana Ekspansi Evaluasi (Setelah Training Sukses)
- Jalankan `test.py` untuk mAP, precision, recall per kelas.
- Confusion matrix & PR curve.
- Visualisasi prediksi (overlay disk + zona hambat). 
- Analisis kesalahan: false positives vs false negatives.

## 8. Potensi Peningkatan Akurasi
- Anchor recalculation (cluster k-means pada bbox). 
- Augmentasi: mosaic, mixup, hsv, blur (diaktifkan selektif untuk menjaga akurasi zona tipis).
- Fine-tuning hyperparams: `box`, `cls`, `obj` gains.
- Multi-scale training (opsional) untuk robust terhadap variasi ukuran zona.

## 9. Metode Evaluasi Klinis (Tahap Lanjut)
- Validasi diameter zona vs standar CLSI/EUCAST (regresi tambahan).
- Integrasi post-processing: ukur diameter dari bounding box zona.
- Korelasi terhadap hasil laboratorium manual.

## 10. Output yang Diharapkan
- Model terlatih (`best.pt`).
- Laporan mAP + confusion matrix.
- Skrip inferensi untuk batch folder citra baru.
- CSV berisi (filename, kelas, skor, koordinat, diameter estimasi).

## 11. Nilai Manfaat
- Mempercepat analisis sensitivitas antibiotik.
- Konsistensi pencatatan zona inhibisi.
- Potensi integrasi ke LIS (Laboratory Information System).

## 12. Risiko & Mitigasi
| Risiko | Mitigasi |
|--------|----------|
| Overfitting (dataset kecil) | Augmentasi & early stopping |
| Class imbalance | Sampling seimbang / augmentasi targeted |
| Zona kabur / redup | Praproses kontras adaptif |
| Kesalahan rotasi | Tambah augmentasi rotasi & validasi |

## 13. Alur Slide Singkat
1. Problem & Motivasi.
2. Dataset & Kelas.
3. Pipeline Konversi & Visualisasi.
4. Arsitektur YOLOv7 & Setup.
5. Tantangan Teknis & Debug.
6. Validasi & Hasil (isi setelah training sukses).
7. Rencana Peningkatan & Ekspansi Klinis.
8. Kesimpulan & Dampak.

## 14. Catatan Penyampaian (Speaker Notes Singkat)
- Tekankan pentingnya akurasi diameter zona untuk keputusan terapi.
- Jelaskan mengapa YOLOv7: trade-off kecepatan vs akurasi deteksi objek kecil.
- Sorot proses debug: path absolut menghindari kegagalan silent.
- Jelaskan potensi integrasi regresi diameter pasca deteksi bounding box.
- Tutup dengan manfaat klinis dan skalabilitas.

## 15. Langkah Berikutnya (Setelah Presentasi)
- Finalisasi model (training penuh 100 epoch).
- Tambah modul evaluasi otomatis.
- Benchmark terhadap baseline manual (20–50 sampel uji).
- Dokumentasikan API inferensi sederhana.

---
Revisi dapat ditambahkan setelah hasil mAP dan contoh prediksi tersedia.
