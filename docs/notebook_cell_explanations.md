# Penjelasan Fungsi Tiap Cell Notebook `yolov7_demo.ipynb`

Notebook ini menyajikan alur end‑to‑end: eksplorasi dataset VOC antibiotik, konversi ke format YOLO, pembuatan YAML konfigurasi, verifikasi anotasi, debug training YOLOv7, serta fallback minimal training.

Di bawah ini penomoran mengikuti urutan cell (1 mulai dari paling atas). ID internal notebook tidak ditampilkan.

## Ringkas Per Cell

**Cell 1 (Markdown)**  Judul notebook dan daftar poin pekerjaan utama (eksplorasi, konversi, split, visualisasi, setup training).

**Cell 2 (Markdown)**  Sub‑header bagian pertama: Setup dan import library.

**Cell 3 (Code)**  Import seluruh dependensi (Path, XML parser, shutil, random, pandas, numpy, PIL, matplotlib). Mendefinisikan path dasar (`BASE_DIR`, `VOC_DIR`, `YOLO_DIR`, `OUTPUT_DIR`), membuat direktori output, mendefinisikan kelas (`CLASS_NAMES`, `CLASS_MAP`), dan menampilkan ringkasan path + kelas.

**Cell 4 (Markdown)**  Header eksplorasi dataset Pascal VOC.

**Cell 5 (Code)**  Memindai file XML/JPG, menghitung distribusi kelas pada sampel (maks 100), mengumpulkan statistik ukuran gambar dan jumlah objek, menampilkan ringkasan distribusi dan deskriptif ukuran.

**Cell 6 (Markdown)**  Header visualisasi ground truth.

**Cell 7 (Code)**  Mendefinisikan fungsi `parse_voc_annotation` (ambil bounding box dari XML) dan `visualize_sample` (plot gambar + kotak). Memilih 6 sampel acak, menampilkan anotasi VOC untuk verifikasi visual.

**Cell 8 (Markdown)**  Header konversi VOC → YOLO.

**Cell 9 (Code)**  Fungsi `voc_to_yolo` untuk konversi koordinat VOC ke format YOLO (class_id, x_center, y_center, width, height ter‑normalisasi, dengan clamp 0‑1). Membuat struktur direktori YOLO (`images/train|val`, `labels/train|val`).

**Cell 10 (Markdown)**  Header proses split dataset (train/val 80/20).

**Cell 11 (Code)**  Menyaring pasangan valid (XML + JPG), mengacak, melakukan split 80/20. Fungsi `process_split` mengonversi tiap anotasi ke YOLO, menyalin gambar, menyimpan label `.txt`. Menampilkan statistik konversi dan total gambar yang berhasil.

**Cell 12 (Markdown)**  Header pembuatan file dataset YAML untuk YOLOv7.

**Cell 13 (Code)**  Regenerasi YAML dataset dengan path absolut ke direktori gambar `train` dan `val` guna menghindari error resolusi path. Menuliskan `antibiogram.yaml` berisi: `train`, `val`, `path`, `nc`, `names`. Mengecek eksistensi direktori dan menampilkan konten YAML.

**Cell 14 (Markdown)**  Header verifikasi konversi YOLO.

**Cell 15 (Code)**  Fungsi `visualize_yolo_labels` untuk membaca label YOLO dan menggambar bounding box pada gambar (mengubah kembali format center/width/height ke pixel rectangle). Menampilkan beberapa contoh dari train set untuk memastikan normalisasi dan penempatan benar.

**Cell 16 (Markdown)**  Header training YOLOv7 + penjelasan eksekusi langsung.

**Cell 17 (Code)**  Cell utama training yang diperkuat dengan diagnostik: 
- Mengecek versi Python/Torch & CUDA.
- Memastikan repo YOLOv7 tersedia (clone jika belum). 
- Install requirements jika ada.
- Validasi YAML & direktori dataset (hitung file, sample gambar, cek label hilang).
- Unduh atau pilih `yolov7.pt` pretrained weights.
- Menyusun command debug (epochs=5, batch-size=8, img=640, workers=0 di Windows) untuk run awal.
- Menjalankan `train.py` dengan `subprocess.run`, menangkap stdout/stderr ke file log.
- Menampilkan potongan awal stdout/stderr, menyimpan ringkas diagnostik (`diagnostics.json`).
- Jika sukses, memberi saran scale‑up (epochs 100, batch-size 16); jika gagal, melempar RuntimeError.

**Cell 18 (Markdown)**  Header analisis log & fallback training.

**Cell 19 (Code)**  Analisis kegagalan training dan strategi fallback: 
- Membaca `train_stderr.log` dan memindai pola error umum (ModuleNotFoundError, CUDA OOM, dsb.).
- Validasi format & range label YOLO (cek 5 token, 0≤nilai≤1, tidak zero width/height).
- Menampilkan daftar penyebab umum. 
- Menyiapkan strategi fallback (`scratch_cfg` atau `pretrained_cpu`). Default di set `scratch_cfg` dengan `--cfg` dan blank weights (start from scratch minimal 1 epoch CPU). 
- Menjalankan training minimal dan menampilkan potongan stderr/stdout. 
- Memberi hasil apakah fallback berhasil atau perlu analisis lebih lanjut.

## Catatan Tambahan
- Penomoran di atas mencerminkan urutan cell saat file terakhir terlampir; jika menambah cell evaluasi/inferensi di masa depan, daftar ini perlu diperbarui.
- Cell 17 fokus debug awal (run singkat) sebelum scaling.
- Cell 19 membantu isolasi akar masalah (misalnya path dataset, format label, modul hilang).

## Saran Lanjutan
1. Setelah debug run sukses (exit code 0), naikkan `--epochs` dan `--batch-size` sesuai VRAM (GPU T500 ~4GB: batch 16 mungkin perlu diuji → mulai 8 lalu naik). 
2. Tambah cell evaluasi (mAP, confusion matrix) menggunakan `test.py` setelah model stabil.
3. Tambah cell inferensi sampel gambar untuk sanity check kualitas prediksi.
4. Simpan parameter dan hasil (mAP, precision/recall) ke markdown atau CSV untuk laporan.

---
Dokumen ini bertujuan mempermudah review struktural notebook saat training sedang berlangsung tanpa harus membuka setiap cell.
