# Manajemen Risiko Proyek Capstone: Deteksi Antibiogram dengan YOLOv7

Dokumen ini menyajikan identifikasi, analisis kualitatif (SWOT dan Root Cause Analysis), serta analisis probabilitas dan dampak (P×I) untuk proyek capstone yang berkaitan dengan otomasi deteksi antibiotik disk dan zona hambat menggunakan YOLOv7.

## 1. Risk Breakdown Structure (RBS)
RBS mengelompokkan risiko secara hierarkis agar mudah dipantau.

- Teknis
  - Integrasi YOLOv7 (dependensi, versi PyTorch/CUDA, kompatibilitas Windows)
  - Keterbatasan GPU/VRAM (NVIDIA T500 ~4GB → OOM, batch kecil)
  - Resolusi path & YAML (spasi path Windows, relatif vs absolut)
  - Kualitas label YOLO (format salah, normalisasi di luar [0,1], zero-width/height)
  - Preprocessing & augmentasi (mosaic/mixup berdampak negatif ke zona tipis)
  - Stabilitas training (workers di Windows, dataloader crash)

- Data
  - Ketidakseimbangan kelas (disk vs zona hambat)
  - Variasi kualitas gambar (pencahayaan, blur, glare)
  - Konsistensi anotasi VOC (box tidak lengkap/keliru)
  - Ukuran dataset (jumlah sampel terbatas untuk generalisasi)

- Proses & Tools
  - Manajemen repo eksternal (update YOLOv7 upstream, perubahan API)
  - Logging & monitoring (kurang insight, sulit debug cepat)
  - Automasi pipeline (konversi VOC→YOLO, validasi label, YAML generation)

- Jadwal & Scope
  - Deadline capstone vs iterasi model
  - Perluasan lingkup (evaluasi mAP, inferensi batch, regresi diameter)
  - Ketergantungan pada pihak lain (review dosen, akses data tambahan)

- Stakeholder
  - Ekspektasi hasil klinis (akurasi diameter zona sesuai CLSI/EUCAST)
  - Kejelasan requirement (definisi keberhasilan, format output)

## 2. Analisis Risiko Kualitatif

### 2.1 SWOT
- Strengths: 
  - Pipeline lengkap (eksplorasi, konversi, verifikasi, training, fallback). 
  - Model YOLOv7 kuat untuk objek kecil, dukungan komunitas. 
- Weaknesses: 
  - VRAM terbatas, batch & epoch perlu kompromi. 
  - Windows path issues (spasi, relatif vs absolut). 
- Opportunities: 
  - Peningkatan akurasi via anchor recalculation, augmentasi terarah, fine-tuning hyp. 
  - Integrasi evaluasi klinis (diameter zona, standar CLSI/EUCAST). 
- Threats: 
  - Upstream changes pada YOLOv7/torch menimbulkan regressions. 
  - Data imbalance & label noise menurunkan mAP.

### 2.2 Root Cause Analysis (RCA)
- Error “Dataset not found” saat training
  - Gejala: path val/train di-resolve ke lokasi salah dalam repo.
  - Akar sebab: YAML memakai path relatif + spasi di Windows → mis-resolve. 
  - Perbaikan: pakai path absolut; validasi eksistensi dir sebelum training.
- Kegagalan training saat start from scratch
  - Gejala: AssertionError karena tidak ada `--cfg` ketika `--weights ''`. 
  - Akar sebab: YOLOv7 mensyaratkan konfigurasi model eksplisit. 
  - Perbaikan: tambahkan `--cfg` (`cfg/training/yolov7.yaml`).
- Dataloader crash/diam tanpa pesan jelas
  - Akar sebab: label YOLO tidak valid (token < 5, nilai di luar [0,1], w/h nol). 
  - Perbaikan: audit label; tambahkan pemeriksaan format/range.
- CUDA OOM / lambat
  - Akar sebab: VRAM 4GB; batch/augmentasi berlebihan. 
  - Perbaikan: batch kecil (8), workers=0, kurangi augmentasi; gunakan CPU fallback.

## 3. Analisis Probabilitas & Dampak (P×I)
Skala penilaian: Probabilitas (P) dan Dampak (I) pada skala 1–5.
- 1: Sangat rendah
- 3: Sedang
- 5: Sangat tinggi
Severity = P × I. Prioritas tinggi jika ≥ 12.

| ID | Kategori | Risiko | Penyebab | P | I | Skor | Respons | Mitigasi/Aksi | Owner | Status |
|----|----------|--------|----------|---|---|------|---------|---------------|-------|--------|
| R1 | Teknis | Path YAML salah → dataset not found | Path relatif + spasi di Windows | 3 | 5 | 15 | Mitigate | Pakai path absolut, cek eksistensi, tulis YAML ulang | Dev | Ditangani (patch) |
| R2 | Teknis | Assertion saat scratch training | Missing `--cfg` | 3 | 4 | 12 | Mitigate | Tambah `--cfg` saat `--weights ''` | Dev | Ditangani |
| R3 | Teknis/Data | Label YOLO invalid | Token <5, nilai di luar [0,1], w/h=0 | 3 | 4 | 12 | Mitigate | Audit label otomatis, perbaiki generator konversi | Dev | Sedang berjalan |
| R4 | Teknis | CUDA OOM | VRAM 4GB (T500) | 4 | 4 | 16 | Mitigate | Batch 8→12 bertahap; turunkan augmentasi; fallback CPU | Dev | Aktif |
| R5 | Proses | Ketergantungan YOLOv7 upstream | Update breaking changes | 2 | 3 | 6 | Accept/Mitigate | Lock commit/versi; tes regresi minimal | Dev | Aktif |
| R6 | Data | Imbalance kelas | Disk ≠ zona hambat | 3 | 3 | 9 | Mitigate | Sampling seimbang; augmentasi targeted | Dev | Direncanakan |
| R7 | Jadwal | Deadline ketat vs iterasi | Iterasi tuning lama | 3 | 4 | 12 | Mitigate | Milestone mingguan; debug run singkat dulu | PM | Aktif |
| R8 | Stakeholder | Ekspektasi klinis tinggi | Akurasi diameter zona | 2 | 4 | 8 | Mitigate | Tambah modul regresi diameter; validasi CLSI/EUCAST | PM/Dev | Direncanakan |
| R9 | Proses | Logging kurang informatif | Sulit analisis cepat | 3 | 3 | 9 | Mitigate | Simpan stdout/stderr; pattern scan error | Dev | Ditangani |
| R10 | Teknis | Dataloader crash di Windows | Workers/IO | 3 | 3 | 9 | Mitigate | `workers=0`, cek file korup | Dev | Aktif |

## 4. Risk Register (Update)
Risk register yang diperbarui berikut mencakup identitas risiko, detail penyebab, rencana respons, serta tindakan.

- R1 (Path YAML → dataset not found)
  - Tindakan: Regenerasi YAML dengan path absolut; cek direktori `train`/`val` sebelum run.
  - Bukti: Log training menunjukkan perbaikan; warning hilang.
- R2 (Scratch tanpa `--cfg`)
  - Tindakan: Tambahkan `--cfg cfg/training/yolov7.yaml` saat kosongkan `--weights`.
- R3 (Label invalid)
  - Tindakan: Tambahkan cell validasi label; perbaiki konversi VOC→YOLO; blacklist sampel bermasalah.
- R4 (CUDA OOM)
  - Tindakan: Batch kecil (8), `img=640`, kurangi augmentasi berat; opsi CPU fallback.
- R7 (Jadwal ketat)
  - Tindakan: Gunakan debug epochs (5) untuk verifikasi pipeline; eskalasi ke 100 setelah stabil.

## 5. Rencana Tindak Lanjut
- Automasi audit label (linting) dan laporan ringkas.
- Kunci versi dependency (requirements, commit YOLOv7) untuk mencegah regressions.
- Tambah evaluasi mAP/PR curve setelah training sukses (masuk risk R8 opsional klinis).
- Dokumentasi playbook debug (checklist cepat) untuk reproducibility.

## 6. Lampiran: Skala Penilaian
- Probabilitas: 1 (rare), 2 (unlikely), 3 (possible), 4 (likely), 5 (almost certain).
- Dampak: 1 (minor), 2 (low), 3 (moderate), 4 (high), 5 (critical).

---
Catatan: Register ini dinamis; pembaruan dilakukan setelah setiap milestone (konversi, training sukses, evaluasi, inferensi).