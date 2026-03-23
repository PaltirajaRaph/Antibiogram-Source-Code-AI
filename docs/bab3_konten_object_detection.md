# BAB 3 - DESAIN SISTEM
## Proposal Tugas Akhir - Deteksi Zona Hambat dan Manajemen Data
**Kontributor: [Nama Anda] - Circle Detection & Database Specialist**

**Cakupan Tanggung Jawab:**
- Deteksi dan pengukuran zona hambat bakteri (inhibition zone detection)
- Perbandingan metode deteksi: Hough Circle Transform, YOLOv7, dan YOLOv9
- Desain dan implementasi sistem database untuk penyimpanan hasil uji
- Integrasi data hasil deteksi dengan modul homografi (Kolega 1) dan UI/UX (Kolega 2)

---

## 3.2 Perbandingan Metodologi Deteksi Zona Hambat

### 3.2.1 Tinjauan Tiga Pendekatan yang Akan Dievaluasi

Penelitian ini akan membandingkan tiga metode deteksi zona hambat untuk menemukan pendekatan optimal yang seimbang antara akurasi, kecepatan, dan kemudahan implementasi pada perangkat mobile:

#### **1. Hough Circle Transform (Metode Klasik)**

**Prinsip Kerja:**
Algoritma Hough Circle Transform merupakan teknik computer vision klasik yang mendeteksi bentuk lingkaran dalam citra dengan cara memindai setiap piksel dan menghitung akumulasi voting pada parameter space (pusat x, y, dan radius r).

**Kelebihan yang Diharapkan:**
- Implementasi sederhana tanpa memerlukan dataset pelatihan
- Beban komputasi ringan, cocok untuk perangkat mobile
- Tidak memerlukan GPU untuk eksekusi
- Deterministik (hasil konsisten untuk input yang sama)

**Keterbatasan yang Diantisipasi:**
- Sensitif terhadap noise dan variasi pencahayaan
- Kesulitan mendeteksi zona hambat yang tidak berbentuk lingkaran sempurna
- Memerlukan tuning parameter manual untuk setiap kondisi pencahayaan berbeda
- Tidak dapat membedakan cakram antibiotik dengan zona hambat (hanya deteksi lingkaran)

**Pseudocode Rencana Implementasi:**
```
FUNCTION detect_zones_hough(image):
    # Pra-pemrosesan
    gray_image = convert_to_grayscale(image)
    blurred = apply_gaussian_blur(gray_image, kernel_size=5)
    
    # Deteksi tepi untuk memperkuat kontur
    edges = canny_edge_detection(blurred, threshold1=50, threshold2=150)
    
    # Deteksi lingkaran menggunakan Hough Transform
    circles = hough_circle_transform(
        edges,
        min_radius = 10,  # Minimum ukuran zona (dalam piksel)
        max_radius = 200, # Maximum ukuran zona
        min_distance_between_circles = 30
    )
    
    # Filter hasil berdasarkan kriteria geometris
    filtered_circles = []
    FOR EACH circle IN circles:
        IF is_valid_zone(circle):
            filtered_circles.append(circle)
    
    RETURN filtered_circles
```

**Target Akurasi:** 60-70% (berdasarkan studi literatur untuk kasus zona tidak sempurna)

---

#### **2. YOLOv7 (Deep Learning - Baseline)**

**Prinsip Kerja:**
YOLOv7 merupakan model deep learning berbasis Convolutional Neural Network (CNN) yang melakukan deteksi objek dalam satu tahap (single-stage detector). Model ini akan dilatih menggunakan dataset cawan petri berlabel untuk mengenali dua kelas objek: cakram antibiotik dan zona hambat.

**Kelebihan yang Diharapkan:**
- Dapat membedakan antara cakram antibiotik (class 0) dan zona hambat (class 1)
- Robust terhadap variasi pencahayaan dan background
- Mampu mendeteksi zona hambat yang tidak berbentuk lingkaran sempurna
- Kecepatan inferensi tinggi (real-time capable)

**Keterbatasan yang Diantisipasi:**
- Memerlukan dataset pelatihan yang besar (minimum 200-300 gambar berlabel)
- Proses pelatihan membutuhkan GPU dan waktu (estimasi 6-12 jam)
- Ukuran model lebih besar (~74 MB) dibanding Hough Transform
- Memerlukan konversi model untuk deployment mobile (TFLite)

**Pseudocode Rencana Implementasi:**
```
FUNCTION train_yolov7_model(dataset):
    # Konfigurasi model
    model = YOLOv7(
        architecture = "yolov7-tiny",  # Varian ringan untuk mobile
        input_size = 640,
        num_classes = 2,  # [ab_disk, inhibition_zone]
        pretrained_weights = "coco_pretrained.pt"  # Transfer learning
    )
    
    # Hyperparameter
    training_config = {
        'epochs': 100,
        'batch_size': 16,
        'learning_rate': 0.001,
        'optimizer': 'SGD',
        'augmentation': True  # Rotasi, flip, brightness adjustment
    }
    
    # Proses pelatihan
    FOR epoch IN range(training_config['epochs']):
        FOR EACH batch IN dataset:
            predictions = model.forward(batch.images)
            loss = calculate_loss(predictions, batch.labels)
            model.backward(loss)
            model.update_weights()
        
        # Validasi setiap epoch
        validation_accuracy = evaluate_model(model, validation_dataset)
        IF validation_accuracy > best_accuracy:
            save_model(model, "best_yolov7.pt")
    
    RETURN model

FUNCTION detect_zones_yolov7(image, model):
    # Pra-pemprosesan
    preprocessed = resize_and_normalize(image, size=640)
    
    # Inferensi
    detections = model.predict(preprocessed)
    
    # Post-processing (NMS, filtering)
    filtered_detections = non_max_suppression(
        detections,
        confidence_threshold = 0.25,
        iou_threshold = 0.45
    )
    
    # Ekstrak hanya zona hambat (class 1)
    zones = [det FOR det IN filtered_detections IF det.class_id == 1]
    
    RETURN zones
```

**Target Akurasi:** 75-85% mAP@0.5 (berdasarkan benchmark model serupa)

---

#### **3. YOLOv9-GELAN (Deep Learning - State-of-the-Art)**

**Prinsip Kerja:**
YOLOv9 merupakan evolusi terbaru dari keluarga YOLO yang menerapkan arsitektur GELAN (Generalized Efficient Layer Aggregation Network) dan mekanisme PGI (Programmable Gradient Information). Model ini dirancang untuk meningkatkan akurasi deteksi objek kecil dengan tetap menjaga efisiensi komputasi.

**Kelebihan yang Diharapkan:**
- Akurasi deteksi lebih tinggi dibanding YOLOv7 (estimasi +5-10%)
- Lebih baik dalam mendeteksi objek kecil (cakram berdiameter 6mm)
- Gradient flow yang lebih stabil, mengurangi risiko overfitting
- Arsitektur lebih efisien dengan jumlah parameter yang sama

**Keterbatasan yang Diantisipasi:**
- Kompleksitas arsitektur lebih tinggi (kurva pembelajaran lebih curam)
- Waktu pelatihan lebih lama (~1.5x dibanding YOLOv7)
- Ukuran model lebih besar (~140-150 MB sebelum konversi)
- Dokumentasi dan komunitas masih terbatas (model relatif baru)

**Pseudocode Rencana Implementasi:**
```
FUNCTION train_yolov9_model(dataset):
    # Konfigurasi model dengan arsitektur GELAN
    model = YOLOv9_GELAN(
        variant = "gelan-c",  # Compact variant
        input_size = 640,
        num_classes = 2,
        pretrained_weights = "gelan-c-coco.pt"  # Transfer learning dari COCO
    )
    
    # Hyperparameter yang dioptimalkan untuk YOLOv9
    training_config = {
        'epochs': 150,  # Lebih banyak epoch untuk konvergensi optimal
        'batch_size': 8,  # Batch lebih kecil karena model lebih besar
        'learning_rate': 0.01,
        'optimizer': 'AdamW',  # Optimizer yang lebih advanced
        'warmup_epochs': 3,  # Gradual learning rate increase
        'mosaic_augmentation': True,  # Augmentasi khusus YOLO
        'close_mosaic_epoch': 135  # Matikan mosaic di epoch akhir
    }
    
    # Proses pelatihan dengan monitoring
    FOR epoch IN range(training_config['epochs']):
        FOR EACH batch IN dataset:
            predictions = model.forward(batch.images)
            
            # Multi-task loss (box, class, DFL)
            loss_box = calculate_box_loss(predictions, batch.labels)
            loss_cls = calculate_class_loss(predictions, batch.labels)
            loss_dfl = calculate_dfl_loss(predictions, batch.labels)  # Distribution Focal Loss
            
            total_loss = loss_box + loss_cls + loss_dfl
            
            model.backward(total_loss)
            model.update_weights()
        
        # Validasi dengan metrik lengkap
        metrics = evaluate_model(model, validation_dataset)
        log_metrics(epoch, metrics)  # Precision, Recall, mAP@0.5, mAP@0.5:0.95
        
        IF metrics['mAP50'] > best_mAP:
            save_model(model, "best_yolov9.pt")
    
    RETURN model

FUNCTION detect_zones_yolov9(image, model):
    # Pra-pemprosesan dengan normalisasi advanced
    preprocessed = preprocess_for_yolov9(image)
    
    # Inferensi dengan optimasi
    with torch.no_grad():  # Disable gradient computation untuk inferensi
        detections = model.predict(preprocessed)
    
    # Post-processing yang lebih sophisticated
    filtered_detections = advanced_nms(
        detections,
        confidence_threshold = 0.3,  # Threshold lebih tinggi
        iou_threshold = 0.45,
        class_agnostic = False  # NMS per-class
    )
    
    # Spatial validation (zona harus memiliki cakram di tengahnya)
    validated_zones = spatial_pairing_validation(filtered_detections)
    
    RETURN validated_zones
```

**Target Akurasi:** 80-90% mAP@0.5 (berdasarkan paper YOLOv9 dan benchmark)

---

### 3.2.2 Matriks Perbandingan Metode

| **Kriteria** | **Hough Circle** | **YOLOv7** | **YOLOv9-GELAN** |
|--------------|------------------|------------|------------------|
| **Akurasi Deteksi (Target)** | 60-70% | 75-85% | 80-90% |
| **Kecepatan Inferensi (Mobile)** | ~50 ms | ~200-300 ms | ~300-400 ms |
| **Ukuran Model** | ~1 KB (kode saja) | ~37 MB (TFLite) | ~37-40 MB (TFLite) |
| **Kebutuhan Dataset** | Tidak ada | 200-300 gambar | 200-300 gambar |
| **Waktu Pelatihan** | Tidak ada | ~6-8 jam | ~8-12 jam |
| **Robustness terhadap Noise** | Rendah | Tinggi | Sangat Tinggi |
| **Kemampuan Klasifikasi** | Tidak ada | 2 kelas | 2 kelas |
| **Kompleksitas Implementasi** | Rendah | Sedang | Tinggi |
| **Kebutuhan GPU** | Tidak | Ya (training) | Ya (training) |
| **Deployment ke Mobile** | Sangat Mudah | Sedang | Sedang |

---

### 3.2.3 Strategi Evaluasi dan Pemilihan Metode Final

**Rencana Metodologi Evaluasi:**

1. **Dataset Pengujian Standar:**
   - Menggunakan validation set yang sama (69 gambar) untuk ketiga metode
   - Ground truth: pengukuran manual oleh 2 analis independen

2. **Metrik Evaluasi:**
   - **Akurasi Deteksi:** Precision, Recall, F1-Score, mAP@0.5
   - **Akurasi Pengukuran:** MAE (Mean Absolute Error) dalam milimeter
   - **Performa:** Waktu inferensi per gambar, memory footprint

3. **Kriteria Keberhasilan:**
   ```
   IF (akurasi_deteksi > 80% AND MAE < 2mm AND waktu_inferensi < 5 detik):
       metode = "ACCEPTABLE untuk deployment"
   ELSE:
       metode = "NEEDS IMPROVEMENT"
   ```

4. **Skenario Pengujian Komparatif:**
   - **Tes A - Kondisi Ideal:** Pencahayaan baik, fokus tajam, perspektif tegak
   - **Tes B - Kondisi Challenging:** Pencahayaan rendah, sedikit blur, sudut miring
   - **Tes C - Zona Non-Circular:** Bakteri dengan zona hambat tidak berbentuk lingkaran sempurna

**Hipotesis Awal:**
- Hough Circle akan unggul dalam kecepatan tetapi lemah dalam akurasi
- YOLOv7 akan memberikan keseimbangan terbaik antara akurasi dan kecepatan
- YOLOv9 akan memberikan akurasi tertinggi dengan trade-off kecepatan sedikit lebih lambat

**Keputusan Akhir akan Didasarkan pada:**
- Jika perbedaan akurasi YOLOv9 vs YOLOv7 < 5% → Pilih YOLOv7 (lebih praktis)
- Jika perbedaan akurasi YOLOv9 vs YOLOv7 ≥ 5% → Pilih YOLOv9 (akurasi prioritas)
- Jika kedua deep learning model gagal → Fallback ke Hough Circle dengan enhancement

---

## 3.3 Arsitektur Sistem yang Diusulkan

### 3.3.1 Diagram Arsitektur Sistem (Fokus: Detection & Database)

```
[Mobile Camera] 
      ↓
[Image Acquisition Module]
      ↓
[Homography Correction] ← Kolega 1
      ↓
┌─────────────────────────────────┐
│  YOLO INFERENCE ENGINE          │
│  - Model: YOLOv9-GELAN-C       │
│  - Format: TFLite (Quantized)  │
│  - Input: 640x640 RGB          │
│  - Output: Bounding Boxes      │
└─────────────────────────────────┘
      ↓
[Post-Processing Module]
  - Confidence Filtering
  - NMS (Non-Max Suppression)
      ↓
┌─────────────────────────────────┐
│  DIAMETER CALCULATION MODULE    │
│  - Pixel-to-Metric Conversion  │
│  - CLSI Classification         │
└─────────────────────────────────┘
      ↓
[Database Storage] ← Kolega 2
      ↓
[Report Generation & UI Display]
```

### Penjelasan Aliran Data yang Direncanakan

Aliran data pada komponen object detection akan dimulai ketika citra hasil koreksi homografi (normalized image) diterima dari modul kolega 1. Citra tersebut akan memiliki dimensi yang sudah distandarisasi (640x640 piksel) dan perspektif yang tegak lurus. 

Data citra kemudian akan masuk ke dalam **YOLO Inference Engine** yang merupakan model deep learning YOLOv9 dengan arsitektur GELAN-C. Model ini akan dikonversi ke format TFLite dan dioptimasi untuk perangkat mobile. Proses inferensi akan menghasilkan prediksi berupa koordinat bounding box, confidence score, dan class label untuk setiap objek yang terdeteksi.

Output mentah dari YOLO selanjutnya akan memasuki tahap **Post-Processing** untuk menyaring hasil deteksi. Proses ini akan menerapkan threshold confidence score (≥0.25) dan algoritma Non-Maximum Suppression untuk menghilangkan deteksi ganda yang overlapping.

Hasil deteksi yang telah difilter kemudian akan diteruskan ke **Diameter Calculation Module**. Modul ini akan mengonversi dimensi bounding box (dalam piksel) menjadi diameter zona hambat dalam satuan milimeter menggunakan rasio pixel-to-metric. Diameter tersebut kemudian akan dibandingkan dengan tabel standar CLSI untuk menentukan klasifikasi resistensi bakteri.

Data hasil pengukuran final (diameter dalam mm dan status klasifikasi R/I/S) akan dikirim ke modul database kolega 2 untuk penyimpanan dan ke UI layer untuk ditampilkan kepada pengguna.

---

## 3.4.4 Desain Konversi Model YOLO untuk Mobile Deployment

### Latar Belakang Kebutuhan Konversi

Model YOLOv9 yang akan dilatih menggunakan framework PyTorch akan menghasilkan file bobot dengan format `.pt` (PyTorch checkpoint). Format ini memiliki ukuran yang besar dan dirancang untuk eksekusi pada lingkungan komputasi desktop/server dengan resource yang melimpah. Untuk deployment pada perangkat mobile yang memiliki keterbatasan memori dan daya komputasi, diperlukan proses konversi dan optimasi model.

### Tahapan Konversi Model

#### 1. Export dari PyTorch ke ONNX (Intermediate Format)

Tahap pertama adalah mengonversi model PyTorch ke format ONNX (Open Neural Network Exchange). ONNX merupakan format universal yang dapat digunakan sebagai jembatan antar framework.

```python
import torch
from pathlib import Path

# Load trained model
model = torch.load('best.pt', map_location='cpu')
model.eval()

# Create dummy input
dummy_input = torch.randn(1, 3, 640, 640)

# Export to ONNX
torch.onnx.export(
    model,
    dummy_input,
    'yolov9_antibiogram.onnx',
    opset_version=12,
    input_names=['images'],
    output_names=['output'],
    dynamic_axes={
        'images': {0: 'batch'},
        'output': {0: 'batch'}
    }
)
```

**Keuntungan format ONNX:**
- Platform-agnostic (dapat dijalankan di berbagai runtime)
- Ukuran file lebih kecil dibanding PyTorch checkpoint
- Mendukung optimasi graph computation

#### 2. Konversi ONNX ke TensorFlow Lite

TensorFlow Lite (TFLite) dipilih sebagai format final karena dukungan native yang sangat baik pada Android dan iOS, serta ekosistem tooling yang matang untuk optimasi mobile.

```python
import tensorflow as tf
import onnx
from onnx_tf.backend import prepare

# Load ONNX model
onnx_model = onnx.load('yolov9_antibiogram.onnx')

# Convert to TensorFlow
tf_rep = prepare(onnx_model)
tf_rep.export_graph('yolov9_tf')

# Convert to TFLite with optimization
converter = tf.lite.TFLiteConverter.from_saved_model('yolov9_tf')

# Apply quantization for size reduction
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.target_spec.supported_types = [tf.int8]

# Convert
tflite_model = converter.convert()

# Save
with open('yolov9_antibiogram.tflite', 'wb') as f:
    f.write(tflite_model)
```

### Teknik Optimasi: Post-Training Quantization

Quantization adalah teknik kompresi model dengan mengubah representasi numerik bobot dan aktivasi dari presisi tinggi (float32) ke presisi rendah (int8 atau float16).

**Prinsip Kerja:**
- **Float32 (Original):** Setiap parameter menggunakan 32 bit (4 bytes)
- **Int8 (Quantized):** Setiap parameter menggunakan 8 bit (1 byte)
- **Rasio Kompresi:** 4:1 (75% reduction)

**Formula Quantization:**
```
quantized_value = round((float_value - min_value) / scale)
scale = (max_value - min_value) / 255
```

**Representasi Dataset untuk Calibration:**
Proses quantization memerlukan dataset representatif untuk mengkalkulasi range nilai aktivasi yang optimal.

```python
def representative_dataset():
    # Load validation images
    val_images = load_validation_set()
    for img in val_images[:100]:  # 100 samples
        img = preprocess(img)  # Normalize to [0,1]
        yield [np.array([img], dtype=np.float32)]

converter.representative_dataset = representative_dataset
```

### Target Perbandingan Ukuran dan Performa Model

| Metrik | Model Original (PyTorch .pt) | Target Model Optimized (TFLite Quantized) |
|--------|------------------------------|-------------------------------------------|
| **Ukuran File** | ~140-150 MB | ~35-40 MB (target) |
| **Presisi Bobot** | Float32 (32-bit) | Int8 (8-bit) |
| **Memori Runtime** | ~400-500 MB | ~100-150 MB (target) |
| **Inference Time (CPU)** | ~800-1000 ms | ~300-400 ms (target) |
| **Akurasi (mAP@0.5)** | Baseline | <2% degradasi (acceptable) |

**Ekspektasi Hasil:**
- **Ukuran:** Reduksi ~75% (4x lebih kecil)
- **Kecepatan:** Peningkatan 2-3x lebih cepat
- **Akurasi:** Degradasi minimal (<2%) yang masih dalam batas toleransi untuk aplikasi klinis

### Validasi Model Konversi

SebeRencana Validasi Model Konversi

Sebelum deployment, model yang telah dikonversi akan divalidasi untuk memastikan tidak ada degradasi signifikan.

**Protokol Validasi yang Akan Diterapkanmark:** Menghitung mAP, Precision, Recall pada validation set
3. **Latency Test:** Mengukur waktu inferensi pada target device (Android/iOS)

```python
# Validation script
def validate_converted_model(tflite_path, test_dataset):
    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()
    
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    predictions = []
    for image, label in test_dataset:
        # Preprocess
        input_data = preprocess_for_tflite(image)
        
        # Inference
        interpreter.set_tensor(input_details[0]['index'], input_data)
        interpreter.invoke()
        output = interpreter.get_tensor(output_details[0]['index'])
        
        predictions.append(output)
    
    # Calculate metrics
    metrics = calculate_detection_metrics(predictions, test_dataset.labels)
    return metrics
```

### Rencana Strategi Deployment

Model TFLite yang akan dikonversi dan divalidasi akan diintegrasikan ke dalam aplikasi mobile dengan strategi sebagai berikut:

**Android (Java/Kotlin):**
```java
// Load TFLite model
Interpreter tflite = new Interpreter(loadModelFile());

// Prepare input
ByteBuffer inputBuffer = convertBitmapToByteBuffer(imageBitmap);

// Run inference
float[][][][] output = new float[1][10][5];
tflite.run(inputBuffer, output);
```

**iOS (Swift):**
```swift
// Load model using Core ML Tools converted TFLite
let model = try YOLOv9(configuration: MLModelConfiguration())

// Create input
let input = YOLOv9Input(image: pixelBuffer)

// Inference
let prediction = try model.prediction(input: input)
```

Model disimpan dalam folder `assets/` aplikasi dan dimuat saat aplikasi pertama kali dijalankan (lazy loading) untuk menghemat waktu startup.

---

## 3.4.5 Desain Perhitungan Diameter Zona Hambat

### Konsep Dasar Pengukuran

Zona hambat (inhibition zone) adalah area bening di sekitar cakram antibiotik tempat bakteri tidak dapat tumbuh. Diameter zona ini menjadi indikator kuantitatif sensitivitas bakteri terhadap antibiotik tertentu. Pengukuran yang akurat sangat krusial karena selisih 1-2 milimeter dapat mengubah klasifikasi resistensi dari "Sensitif" menjadi "Resisten".

### Input Data dari YOLO Detection

Model YOLO menghasilkan output dalam format bounding box dengan struktur data sebagai berikut:

```
Detection Output:
[
  class_id: 1,                    # 0=ab_disk, 1=inhibition_zone
  confidence: 0.87,               # Skor kepercayaan (0-1)
  bbox: [x_center, y_center, w, h] # Koordinat normalized (0-1)
]

Contoh konkret:
[
  class_id: 1,
  confidence: 0.92,
  bbox: [0.512, 0.487, 0.234, 0.241]  # normalized coordinates
]
```

**Keterangan:**
- `x_center`, `y_center`: Koordinat pusat bounding box (relatif terhadap dimensi gambar)
- `w`, `h`: Lebar dan tinggi bounding box (relatif terhadap dimensi gambar)
- Semua nilai dalam range [0, 1] (normalized)

### Tahap 1: Denormalisasi Koordinat

Karena output YOLO menggunakan koordinat normalized, langkah pertama adalah mengonversi ke koordinat piksel absolut.

**Formula Denormalisasi:**
```
x_center_pixel = x_center_normalized × image_width
y_center_pixel = y_center_normalized × image_height
width_pixel = width_normalized × image_width
height_pixel = height_normalized × image_height
```

**Contoh Kalkulasi:**
```
Image dimensions: 640 × 640 pixels
Normalized bbox: [0.512, 0.487, 0.234, 0.241]

x_center_pixel = 0.512 × 640 = 327.68 px
y_center_pixel = 0.487 × 640 = 311.68 px
width_pixel = 0.234 × 640 = 149.76 px
height_pixel = 0.241 × 640 = 154.24 px
```

### Tahap 2: Ekstraksi Diameter Zona Hambat

Zona hambat idealnya berbentuk lingkaran. Namun dalam praktik, bentuknya sering tidak sempurna akibat variabilitas biologis. Bounding box YOLO menangkap area persegi panjang yang mengelilingi zona tersebut.

**Strategi Pengukuran Diameter:**

Terdapat tiga pendekatan yang dapat digunakan:

1. **Pendekatan Konservatif (Minimum):**
   ```
   diameter_pixel = min(width_pixel, height_pixel)
   ```
   Mengambil dimensi terkecil. Cocok untuk standar ketat.

2. **Pendekatan Rata-rata (Average):**
   ```
   diameter_pixel = (width_pixel + height_pixel) / 2
   ```
   Mengasumsikan zona berbentuk mendekati lingkaran.

3. **Pendekatan Liberal (Maximum):**
   ```
   diameter_pixel = max(width_pixel, height_pixel)
   ```
   Mengambil dimensi terbesar untuk sensitivitas tinggi.

**Sistem ini menggunakan pendekatan rata-rata** karena memberikan keseimbangan antara akurasi dan robustness terhadap noise.

```python
def calculate_diameter_pixels(bbox, img_width, img_height):
    """
    Calculate diameter from YOLO bounding box
    
    Args:
        bbox: [x_center, y_center, width, height] (normalized)
        img_width: Image width in pixels
        img_height: Image height in pixels
    
    Returns:
        diameter_pixels: Average diameter in pixels
    """
    # Denormalize
    width_px = bbox[2] * img_width
    height_px = bbox[3] * img_height
    
    # Calculate average diameter
    diameter_px = (width_px + height_px) / 2
    
    return diameter_px
```

**Contoh Eksekusi:**
```
width_pixel = 149.76 px
height_pixel = 154.24 px

diameter_pixel = (149.76 + 154.24) / 2 = 152.00 px
```

### Tahap 3: Konversi Pixel ke Milimeter (Pixel-to-Metric Ratio)

Untuk mengonversi diameter dalam piksel menjadi satuan milimeter, sistem memerlukan faktor konversi yang disebut **pixel-to-metric ratio**. Rasio ini dikalkulasi berdasarkan objek referensi dengan ukuran fisik yang diketahui.

**Objek Referensi:**
- **Cawan Petri Standar:** Diameter 90 mm (standar laboratorium mikrobiologi)
- Deteksi dilakukan pada tahap awal menggunakan algoritma Hough Circle Detection

**Formula Kalibrasi:**
```
pixel_per_mm = diameter_petri_pixels / diameter_petri_mm

Contoh:
diameter_petri_pixels = 800 px (terdeteksi dari gambar)
diameter_petri_mm = 90 mm (standar fisik)

pixel_per_mm = 800 / 90 = 8.889 px/mm
```

**Formula Konversi Diameter:**
```
diameter_mm = diameter_pixels / pixel_per_mm

Contoh:
diameter_pixels = 152.00 px
pixel_per_mm = 8.889 px/mm

diameter_mm = 152.00 / 8.889 = 17.10 mm
```

**Implementasi Kode:**
```python
def pixel_to_mm(diameter_pixels, petri_diameter_pixels, petri_diameter_mm=90):
    """
    Convert pixel measurement to millimeters
    
    Args:
        diameter_pixels: Diameter of zone in pixels
        petri_diameter_pixels: Detected petri dish diameter in pixels
        petri_diameter_mm: Physical petri dish diameter (default 90mm)
    
    Returns:
        diameter_mm: Diameter in millimeters
    """
    # Calculate calibration ratio
    px_per_mm = petri_diameter_pixels / petri_diameter_mm
    
    # Convert to mm
    diameter_mm = diameter_pixels / px_per_mm
    
    # Round to 1 decimal place (clinical standard)
    diameter_mm = round(diameter_mm, 1)
    
    return diameter_mm
```

### Tahap 4: Pembulatan dan Validasi

Standar CLSI merekomendasikan pembulatan diameter ke **0.5 mm terdekat** untuk konsistensi antar laboratorium.

**Fungsi Pembulatan:**
```python
def round_to_nearest_half(diameter_mm):
    """
    Round to nearest 0.5 mm (CLSI standard)
    
    Examples:
        17.1 mm → 17.0 mm
        17.3 mm → 17.5 mm
        17.8 mm → 18.0 mm
    """
    return round(diameter_mm * 2) / 2
```

**Validasi Range:**
Zona hambat yang valid memiliki diameter dalam range tertentu. Deteksi di luar range dianggap error.

```python
def validate_diameter(diameter_mm, min_valid=6.0, max_valid=50.0):
    """
    Validate measured diameter is within biological range
    
    Args:
        diameter_mm: Measured diameter
        min_valid: Minimum biologically plausible diameter
        max_valid: Maximum biologically plausible diameter
    
    Returns:
        is_valid: Boolean
        message: Error message if invalid
    """
    if diameter_mm < min_valid:
        return False, f"Diameter too small ({diameter_mm}mm < {min_valid}mm)"
    
    if diameter_mm > max_valid:
        return False, f"Diameter too large ({diameter_mm}mm > {max_valid}mm)"
    
    return True, "Valid"
```

### Tahap 5: Klasifikasi CLSI (Resisten/Intermediate/Sensitif)

Diameter yang telah dihitung kemudian dibandingkan dengan tabel interpretasi CLSI untuk menentukan status resistensi.

**Tabel CLSI (Contoh: E. coli vs Ciprofloxacin):**

| Status | Diameter Zona Hambat |
|--------|---------------------|
| Resistant (R) | ≤ 15 mm |
| Intermediate (I) | 16-20 mm |
| Susceptible (S) | ≥ 21 mm |

**Fungsi Klasifikasi:**
```python
def classify_resistance(diameter_mm, antibiotic, bacteria):
    """
    Classify resistance based on CLSI breakpoints
    
    Args:
        diameter_mm: Measured zone diameter
        antibiotic: Antibiotic code (e.g., "CIP")
        bacteria: Bacteria genus (e.g., "E.coli")
    
    Returns:
        classification: "R", "I", or "S"
        interpretation: Full text interpretation
    """
    # Load CLSI breakpoint from database
    breakpoint = get_clsi_breakpoint(antibiotic, bacteria)
    
    if diameter_mm <= breakpoint['resistant_max']:
        return "R", "Resistant"
    elif diameter_mm <= breakpoint['intermediate_max']:
        return "I", "Intermediate"
    else:
        return "S", "Susceptible"
```

### Diagram Alur Lengkap Perhitungan

```
[YOLO Detection Output]
  bbox: [0.512, 0.487, 0.234, 0.241]
           ↓
[Denormalization]
  width_px = 149.76, height_px = 154.24
           ↓
[Diameter Calculation]
  diameter_px = (149.76 + 154.24) / 2 = 152.00 px
           ↓
[Calibration (Petri Dish Reference)]
  petri_px = 800, petri_mm = 90
  px_per_mm = 800/90 = 8.889
           ↓
[Pixel-to-MM Conversion]
  diameter_mm = 152.00 / 8.889 = 17.10 mm
           ↓
[CLSI Rounding]
  diameter_mm = 17.0 mm (rounded to 0.5)
           ↓
[Validation]
  ✓ Valid (6mm < 17.0mm < 50mm)
           ↓
[CLSI Classification]
  Antibiotic: Ciprofloxacin
  Bacteria: E.coli
  Result: INTERMEDIATE (16-20 mm range)
           ↓
[Output to Database & UI]
```

### Handling Kasus Khusus

**1. Multiple Zona dalam Satu Gambar:**
```python
def process_multiple_zones(detections):
    """Process multiple antibiotic discs in one image"""
    results = []
    for detection in detections:
        if detection['class_id'] == 1:  # inhibition zone
            diameter = calculate_diameter(detection)
            results.append({
                'position': detection['bbox'],
                'diameter_mm': diameter,
                'classification': classify_resistance(diameter)
            })
    return results
```

**2. Zona Tidak Terdeteksi (No Growth):**
- Jika tidak ada deteksi zona hambat → Diameter = 0 mm
- Interpretasi otomatis: **Fully Resistant**

**3. Zona Terlalu Kecil (Touching Disc):**
- Jika diameter < 6 mm → Diameter dianggap = diameter cakram (6mm)
- Interpretasi: **Resistant**

### Akurasi dan Error Analysis

**Sumber Error Potensial:**
1. **Kesalahan Deteksi YOLO:** Bounding box tidak presisi (±2-3 pixel)
2. **Kesalahan Kalibrasi:** Deteksi diameter petri dish kurang akurat
3. **Distorsi Optik:** Lensa kamera menyebabkan aberasi di tepi gambar
4. **Variabilitas Biologis:** Zona tidak berbentuk lingkaran sempurna

**Estimasi Total Error:**
```
Error_total = √(Error_detection² + Error_calibration² + Error_optical²)
            = √(0.5² + 0.3² + 0.2²)
            = √(0.25 + 0.09 + 0.04)
            = √0.38
            = 0.62 mm

Margin of Error: ±0.6 mm (acceptable for clinical use)
```

---

## 3.4.6 Desain Post-Processing Deteksi YOLO

### Tujuan Post-Processing

Output mentah dari model YOLO dapat mengandung:
- **False Positives:** Deteksi objek yang bukan zona hambat (misalnya, bayangan atau kontaminasi pada cawan)
- **Duplicate Detections:** Satu zona terdeteksi berkali-kali dengan bounding box yang overlapping
- **Low Confidence Predictions:** Deteksi dengan tingkat kepercayaan rendah yang tidak reliable

Post-processing bertujuan memfilter dan membersihkan hasil deteksi agar hanya prediksi yang valid dan akurat yang diteruskan ke tahap perhitungan diameter.

### Tahap 1: Confidence Score Filtering

Setiap deteksi YOLO memiliki confidence score yang merepresentasikan tingkat keyakinan model bahwa objek yang terdeteksi benar-benar merupakan kelas yang diprediksi.

**Formula Confidence Score:**
```
confidence = P(object) × IoU(predicted_box, ground_truth)

Dimana:
- P(object): Probabilitas ada objek di dalam box
- IoU: Intersection over Union (overlap dengan ground truth)
```

**Threshold Selection:**
Berdasarkan analisis ROC curve pada validation dataset, threshold optimal dipilih pada nilai yang memaksimalkan F1-score.

```python
def filter_by_confidence(detections, confidence_threshold=0.25):
    """
    Filter detections based on confidence score
    
    Args:
        detections: List of detection objects
        confidence_threshold: Minimum confidence (0-1)
    
    Returns:
        filtered_detections: Only high-confidence detections
    """
    filtered = []
    for det in detections:
        if det['confidence'] >= confidence_threshold:
            filtered.append(det)
    
    return filtered

# Logging untuk debugging
print(f"Original detections: {len(detections)}")
print(f"After confidence filtering: {len(filtered)}")
print(f"Removed low-confidence: {len(detections) - len(filtered)}")
```

**Rencana Threshold Selection:**
- **0.25:** Direncanakan sebagai nilai optimal berdasarkan literatur untuk balance antara precision dan recall
- **Alternative Thresholds yang Akan Dievaluasi:**
  - 0.10 (High Recall): Untuk menangkap lebih banyak zona dengan risiko false positive lebih tinggi
  - 0.50 (High Precision): Untuk mengurangi false positive dengan risiko miss detection lebih tinggi
- Nilai final akan ditentukan berdasarkan eksperimen pada validation set

### Tahap 2: Non-Maximum Suppression (NMS)

NMS adalah algoritma untuk menghilangkan deteksi ganda (duplicate) yang terjadi ketika satu objek terdeteksi berkali-kali dengan bounding box yang saling tumpang tindih.

**Prinsip Kerja NMS:**

1. **Urutkan** deteksi berdasarkan confidence score (tertinggi ke terendah)
2. **Pilih** deteksi dengan confidence tertinggi sebagai "master"
3. **Hitung IoU** antara master dengan semua deteksi lainnya
4. **Hapus** deteksi yang memiliki IoU > threshold (dianggap duplicate)
5. **Ulangi** untuk deteksi berikutnya yang belum diproses

**Formula Intersection over Union (IoU):**
```
IoU = Area_of_Intersection / Area_of_Union

Contoh:
Box A: (x1=100, y1=100, x2=200, y2=200)
Box B: (x1=150, y1=150, x2=250, y2=250)

Intersection:
  x_left = max(100, 150) = 150
  y_top = max(100, 150) = 150
  x_right = min(200, 250) = 200
  y_bottom = min(200, 250) = 200
  Area_Intersection = (200-150) × (200-150) = 2500

Union:
  Area_A = (200-100) × (200-100) = 10000
  Area_B = (250-150) × (250-150) = 10000
  Area_Union = 10000 + 10000 - 2500 = 17500

IoU = 2500 / 17500 = 0.143 (14.3% overlap)
```

**Implementasi NMS:**
```python
def non_max_suppression(detections, iou_threshold=0.45):
    """
    Apply Non-Maximum Suppression to remove duplicate detections
    
    Args:
        detections: List of detection dicts with 'bbox' and 'confidence'
        iou_threshold: Maximum allowed IoU for keeping both boxes
    
    Returns:
        suppressed_detections: Filtered list without duplicates
    """
    if len(detections) == 0:
        return []
    
    # Sort by confidence (descending)
    detections = sorted(detections, 
                       key=lambda x: x['confidence'], 
                       reverse=True)
    
    keep = []
    while len(detections) > 0:
        # Take highest confidence detection
        current = detections[0]
        keep.append(current)
        detections = detections[1:]
        
        # Remove overlapping detections
        filtered = []
        for det in detections:
            iou = calculate_iou(current['bbox'], det['bbox'])
            if iou <= iou_threshold:
                filtered.append(det)
        
        detections = filtered
    
    return keep

def calculate_iou(box1, box2):
    """Calculate Intersection over Union between two boxes"""
    # box format: [x_center, y_center, width, height]
    # Convert to [x1, y1, x2, y2]
    box1_coords = [
        box1[0] - box1[2]/2,  # x1
        box1[1] - box1[3]/2,  # y1
        box1[0] + box1[2]/2,  # x2
        box1[1] + box1[3]/2   # y2
    ]
    
    box2_coords = [
        box2[0] - box2[2]/2,
        box2[1] - box2[3]/2,
        box2[0] + box2[2]/2,
        box2[1] + box2[3]/2
    ]
    
    # Calculate intersection
    x_left = max(box1_coords[0], box2_coords[0])
    y_top = max(box1_coords[1], box2_coords[1])
    x_right = min(box1_coords[2], box2_coords[2])
    y_bottom = min(box1_coords[3], box2_coords[3])
    
    if x_right < x_left or y_bottom < y_top:
        return 0.0  # No intersection
    
    intersection_area = (x_right - x_left) * (y_bottom - y_top)
    
    # Calculate union
    box1_area = (box1_coords[2] - box1_coords[0]) * (box1_coords[3] - box1_coords[1])
    box2_area = (box2_coords[2] - box2_coords[0]) * (box2_coords[3] - box2_coords[1])
    union_area = box1_area + box2_area - intersection_area
    
    iou = intersection_area / union_area
    return iou
```

**NMS Threshold Selection:**
- **0.45:** Standar untuk object detection
  - Mempertahankan deteksi yang overlap < 45%
  - Menghapus deteksi yang overlap ≥ 45% (dianggap sama)

### Tahap 3: Class-Specific Filtering

Sistem mendeteksi dua kelas objek:
- **Class 0:** Antibiotic Disc (cakram antibiotik)
- **Class 1:** Inhibition Zone (zona hambat)

Untuk pengukuran diameter, hanya deteksi **Class 1** yang diproses.

```python
def filter_by_class(detections, target_class=1):
    """
    Filter detections to keep only specific class
    
    Args:
        detections: All detections from YOLO
        target_class: Class ID to keep (1 = inhibition_zone)
    
    Returns:
        class_filtered: Only target class detections
    """
    return [det for det in detections if det['class_id'] == target_class]
```

### Tahap 4: Spatial Validation (Pairing Disc-Zone)

Setiap zona hambat harus memiliki cakram antibiotik di pusatnya. Validasi ini memastikan zona yang terdeteksi valid secara biologis.

```python
def validate_disc_zone_pairing(disc_detections, zone_detections):
    """
    Ensure each zone has a corresponding disc at its center
    
    Args:
        disc_detections: List of Class 0 (disc) detections
        zone_detections: List of Class 1 (zone) detections
    
    Returns:
        valid_zones: Zones with corresponding disc
        orphan_zones: Zones without disc (possible false positive)
    """
    valid_zones = []
    orphan_zones = []
    
    for zone in zone_detections:
        zone_center = (zone['bbox'][0], zone['bbox'][1])
        has_disc = False
        
        for disc in disc_detections:
            disc_center = (disc['bbox'][0], disc['bbox'][1])
            distance = euclidean_distance(zone_center, disc_center)
            
            # Disc should be within 10% of zone radius
            zone_radius = max(zone['bbox'][2], zone['bbox'][3]) / 2
            tolerance = zone_radius * 0.1
            
            if distance <= tolerance:
                has_disc = True
                zone['paired_disc'] = disc
                break
        
        if has_disc:
            valid_zones.append(zone)
        else:
            orphan_zones.append(zone)
            print(f"Warning: Zone without disc at {zone_center}")
    
    return valid_zones, orphan_zones

def euclidean_distance(point1, point2):
    """Calculate Euclidean distance between two points"""
    return ((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)**0.5
```

### Tahap 5: Outlier Removal (Size-based)

Deteksi dengan ukuran abnormal (terlalu besar atau terlalu kecil) kemungkinan adalah error.

```python
def remove_size_outliers(detections, min_size=0.02, max_size=0.5):
    """
    Remove detections with abnormal size
    
    Args:
        detections: List of detections
        min_size: Minimum bbox area (normalized)
        max_size: Maximum bbox area (normalized)
    
    Returns:
        size_filtered: Detections within valid size range
    """
    filtered = []
    for det in detections:
        area = det['bbox'][2] * det['bbox'][3]  # width × height
        
        if min_size <= area <= max_size:
            filtered.append(det)
        else:
            print(f"Outlier removed: area={area:.4f} outside [{min_size}, {max_size}]")
    
    return filtered
```

**Size Thresholds:**
- **min_size = 0.02 (2%):** Zona terlalu kecil (< 90px pada gambar 640px) → False positive
- **max_size = 0.5 (50%):** Zona terlalu besar (> 320px) → Deteksi error

### Pipeline Post-Processing Lengkap

```python
def post_process_detections(raw_detections, config):
    """
    Complete post-processing pipeline
    
    Args:
        raw_detections: Raw YOLO output
        config: Configuration dict with thresholds
    
    Returns:
        final_detections: Cleaned, valid detections ready for measurement
    """
    # Step 1: Confidence filtering
    confident_dets = filter_by_confidence(
        raw_detections, 
        confidence_threshold=config['conf_threshold']
    )
    print(f"Step 1: {len(confident_dets)}/{len(raw_detections)} passed confidence filter")
    
    # Step 2: Non-Maximum Suppression
    nms_dets = non_max_suppression(
        confident_dets,
        iou_threshold=config['nms_threshold']
    )
    print(f"Step 2: {len(nms_dets)}/{len(confident_dets)} after NMS")
    
    # Step 3: Class filtering (zones only)
    zone_dets = filter_by_class(nms_dets, target_class=1)
    disc_dets = filter_by_class(nms_dets, target_class=0)
    print(f"Step 3: {len(zone_dets)} zones, {len(disc_dets)} discs")
    
    # Step 4: Disc-zone pairing validation
    valid_zones, orphan_zones = validate_disc_zone_pairing(disc_dets, zone_dets)
    print(f"Step 4: {len(valid_zones)} valid pairs, {len(orphan_zones)} orphans removed")
    
    # Step 5: Size outlier removal
    final_dets = remove_size_outliers(
        valid_zones,
        min_size=config['min_size'],
        max_size=config['max_size']
    )
    print(f"Step 5: {len(final_dets)} final detections")
    
    return final_dets

# Configuration
config = {
    'conf_threshold': 0.25,
    'nms_threshold': 0.45,
    'min_size': 0.02,
    'max_size': 0.5
}
```

### Visualisasi Hasil Post-Processing

```python
def visualize_post_processing(image, raw_dets, final_dets):
    """
    Visualize before/after post-processing
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # Before post-processing
    ax1.imshow(image)
    for det in raw_dets:
        draw_bbox(ax1, det, color='red', alpha=0.3)
    ax1.set_title(f"Before: {len(raw_dets)} detections")
    
    # After post-processing
    ax2.imshow(image)
    for det in final_dets:
        draw_bbox(ax2, det, color='green', alpha=0.7)
        # Add diameter label
        diameter = calculate_diameter(det)
        add_text(ax2, det, f"{diameter:.1f}mm")
    ax2.set_title(f"After: {len(final_dets)} valid detections")
    
    plt.show()
```

---

## 3.8 Desain Integrasi Komponen

### Overview Integrasi

Sistem antibiogram detection terdiri dari tiga komponen utama yang dikembangkan oleh tiga anggota tim:
1. **Homography Correction (Kolega 1):** Koreksi perspektif gambar
2. **Object Detection & Measurement (Anda):** Deteksi zona dan perhitungan diameter
3. **Database & Reporting (Kolega 2):** Penyimpanan data dan laporan

Integrasi yang baik memerlukan kontrak interface yang jelas dan standar format data antar komponen.

### Interface Contract: Homography → Object Detection

**Input yang Diterima:**
```python
# Data structure dari Homography Module
corrected_image_data = {
    'image': numpy.ndarray,          # Image array (H, W, 3) RGB format
    'dimensions': {
        'width': 640,                # Pixels
        'height': 640                # Pixels
    },
    'calibration': {
        'petri_diameter_px': 800,    # Detected petri diameter in pixels
        'petri_diameter_mm': 90,     # Physical petri diameter
        'px_per_mm': 8.889           # Calibration ratio
    },
    'metadata': {
        'timestamp': '2026-01-19T10:30:00',
        'original_resolution': (1920, 1080),
        'transformation_matrix': numpy.ndarray  # 3x3 homography matrix
    }
}
```

**Validation Check:**
```python
def validate_homography_output(data):
    """Validate input from homography module"""
    required_keys = ['image', 'dimensions', 'calibration', 'metadata']
    
    for key in required_keys:
        if key not in data:
            raise ValueError(f"Missing required key: {key}")
    
    # Validate image
    if not isinstance(data['image'], np.ndarray):
        raise TypeError("Image must be numpy array")
    
    if data['image'].shape != (640, 640, 3):
        raise ValueError(f"Image shape must be (640,640,3), got {data['image'].shape}")
    
    # Validate calibration
    if data['calibration']['px_per_mm'] <= 0:
        raise ValueError("Invalid calibration ratio")
    
    return True
```

### Interface Contract: Object Detection → Database

**Output yang Dikirim:**
```python
# Data structure untuk Database Module
detection_results = {
    'test_id': 'TEST-20260119-001',
    'timestamp': '2026-01-19T10:35:42',
    'image_metadata': {
        'original_path': '/storage/images/sample001.jpg',
        'processed_path': '/storage/processed/sample001_detected.jpg',
        'resolution': (640, 640)
    },
    'calibration': {
        'px_per_mm': 8.889,
        'petri_diameter_mm': 90
    },
    'detections': [
        {
            'zone_id': 1,
            'antibiotic_code': 'CIP',  # Ciprofloxacin
            'antibiotic_name': 'Ciprofloxacin',
            'disc_location': {
                'x_center': 327.5,
                'y_center': 311.2
            },
            'zone_bbox': {
                'x_center': 327.5,
                'y_center': 311.2,
                'width': 149.76,
                'height': 154.24
            },
            'measurements': {
                'diameter_pixels': 152.00,
                'diameter_mm': 17.0,  # Rounded to 0.5mm
                'diameter_mm_raw': 17.10  # Before rounding
            },
            'classification': {
                'status': 'I',  # R, I, or S
                'interpretation': 'Intermediate',
                'clsi_breakpoint': {
                    'resistant_max': 15,
                    'intermediate_max': 20,
                    'susceptible_min': 21
                }
            },
            'quality_metrics': {
                'confidence_score': 0.92,
                'detection_valid': True,
                'has_paired_disc': True
            }
        },
        # ... more detections
    ],
    'summary': {
        'total_zones_detected': 6,
        'valid_zones': 5,
        'rejected_zones': 1,
        'processing_time_ms': 342
    }
}
```

**Database Insertion Function:**
```python
def send_to_database(detection_results):
    """
    Send detection results to database module
    
    Args:
        detection_results: Formatted detection data
    
    Returns:
        success: Boolean indicating successful insertion
        test_id: Database record ID
    """
    try:
        # Validate data structure
        validate_detection_results(detection_results)
        
        # Call database module API
        response = database_module.insert_test_result(detection_results)
        
        if response['success']:
            print(f"✓ Data saved to database with ID: {response['test_id']}")
            return True, response['test_id']
        else:
            print(f"✗ Database insertion failed: {response['error']}")
            return False, None
            
    except Exception as e:
        print(f"Error sending to database: {str(e)}")
        return False, None
```

### Complete Integration Pipeline

```python
class AntibioticDetectionPipeline:
    """
    Main pipeline integrating all components
    """
    
    def __init__(self):
        self.homography_module = HomographyCorrection()  # Kolega 1
        self.yolo_detector = YOLODetector()              # Your module
        self.database_module = DatabaseManager()         # Kolega 2
        
    def process_image(self, raw_image_path):
        """
        End-to-end processing pipeline
        
        Args:
            raw_image_path: Path to raw camera image
        
        Returns:
            result: Complete detection results
        """
        # Step 1: Homography correction (Kolega 1)
        print("Step 1: Applying homography correction...")
        corrected_data = self.homography_module.correct_perspective(
            raw_image_path
        )
        
        if not corrected_data['success']:
            return {'error': 'Homography correction failed'}
        
        # Step 2: YOLO detection (Your module)
        print("Step 2: Running YOLO detection...")
        raw_detections = self.yolo_detector.detect(
            corrected_data['image']
        )
        
        # Step 3: Post-processing
        print("Step 3: Post-processing detections...")
        filtered_detections = self.yolo_detector.post_process(
            raw_detections
        )
        
        # Step 4: Diameter calculation
        print("Step 4: Calculating diameters...")
        measurements = []
        for det in filtered_detections:
            diameter_px = calculate_diameter_pixels(
                det['bbox'],
                corrected_data['dimensions']['width'],
                corrected_data['dimensions']['height']
            )
            
            diameter_mm = pixel_to_mm(
                diameter_px,
                corrected_data['calibration']['petri_diameter_px']
            )
            
            classification = classify_resistance(
                diameter_mm,
                det['antibiotic'],
                det['bacteria']
            )
            
            measurements.append({
                'detection': det,
                'diameter_mm': diameter_mm,
                'classification': classification
            })
        
        # Step 5: Format for database
        print("Step 5: Formatting results...")
        db_data = self.format_for_database(
            corrected_data,
            measurements
        )
        
        # Step 6: Save to database (Kolega 2)
        print("Step 6: Saving to database...")
        success, test_id = self.database_module.save_results(db_data)
        
        if success:
            print(f"✓ Pipeline completed successfully. Test ID: {test_id}")
        
        return {
            'success': success,
            'test_id': test_id,
            'measurements': measurements,
            'total_zones': len(measurements)
        }
```

### Error Handling & Fallback Strategies

```python
class IntegrationErrorHandler:
    """Handle errors in component integration"""
    
    @staticmethod
    def handle_homography_failure(raw_image):
        """
        Fallback if homography fails
        """
        print("⚠ Homography correction failed")
        print("  → Using raw image with manual calibration")
        
        # Prompt user to enter petri diameter manually
        petri_px = detect_petri_manually(raw_image)
        
        return {
            'image': raw_image,
            'calibration': {
                'petri_diameter_px': petri_px,
                'px_per_mm': petri_px / 90
            },
            'warning': 'Manual calibration used'
        }
    
    @staticmethod
    def handle_detection_failure(image):
        """
        Fallback if YOLO detection fails
        """
        print("⚠ YOLO detection failed")
        print("  → Switching to fallback circle detection")
        
        # Use traditional Hough Circle Detection
        circles = cv2.HoughCircles(
            image,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=50
        )
        
        return {
            'detections': circles,
            'method': 'fallback_hough',
            'warning': 'Using fallback detection method'
        }
```

### Data Flow Diagram

```
┌─────────────────────────┐
│   User Captures Image   │
│   (Mobile Camera)       │
└───────────┬─────────────┘
            │
            ↓
┌─────────────────────────┐
│  HOMOGRAPHY MODULE      │ ← Kolega 1
│  - Perspective Correct  │
│  - Calibration          │
└───────────┬─────────────┘
            │
            │ corrected_image_data
            ↓
┌─────────────────────────┐
│  YOLO DETECTION         │ ← You
│  - Inference            │
│  - Post-processing      │
│  - Diameter Calc        │
│  - CLSI Classification  │
└───────────┬─────────────┘
            │
            │ detection_results
            ↓
┌─────────────────────────┐
│  DATABASE MODULE        │ ← Kolega 2
│  - Data Storage         │
│  - History Tracking     │
│  - Report Generation    │
└───────────┬─────────────┘
            │
            ↓
┌─────────────────────────┐
│  UI DISPLAY             │
│  - Show Results         │
│  - Visualize Zones      │
│  - Export Report        │
└─────────────────────────┘
```

---

## 3.9 Desain Validasi dan Testing
Rencana Validasi dan Testing

### Strategi Validasi Akurasi yang Diusulkan

Validasi sistem akan dilakukan dengan membandingkan hasil pengukuran otomatis terhadap ground truth (pengukuran manual menggunakan kaliper digital).

### Rencana Dataset Validasi

**Spesifikasi Target:**
- **Jumlah sampel:** Minimal 50-100 gambar (validation set)
- **Total zona hambat:** Estimasi 300-500 zona
- **Diversity:** Berbagai jenis antibiotik dan bakteri
- **Ground truth:** Akan d
### Metrik Evaluasi

**1. Mean Absolute Error (MAE):**
```
MAE = (1/n) × Σ|predicted_diameter - actual_diameter|

Interpretasi:
- MAE < 1.0 mm: Excellent
- MAE < 2.0 mm: Acceptable (clinical standard)
- MAE ≥ 2.0 mm: Needs improvement
```

**2. Root Mean Square Error (RMSE):**
```
RMSE = √[(1/n) × Σ(predicted - actual)²]

Interpretasi:
- Lebih sensitif terhadap outlier besar
- Menghukum kesalahan besar lebih berat
```

**3. Classification Accuracy:**
```
Accuracy = (Correct Classifications) / (Total Zones) × 100%

Contoh:
- Predicted: S (Susceptible)
- Actual: S
→ Correct ✓

- Predicted: R (Resistant)
- Actual: I (Intermediate)
→ Incorrect ✗
```

**4. Confusion Matrix (Classification):**
```
                Actual
              R    I    S
Predicted  R  45   2    0
           I  3    68   5
           S  0    4    214

Precision (S) = 214 / (214+5+0) = 97.7%
Recall (S) = 214 / (214+4) = 98.2%
```

### Protokol Testing

```python
def validate_system(test_dataset):
    """
    Complete validation protocol
    
    Args:
        test_dataset: List of (image, ground_truth) pairs
    
    Returns:
        validation_report: Dict with all metrics
    """
    predictions = []
    ground_truths = []
    errors = []
    
    for image_path, gt_data in test_dataset:
        # Run detection pipeline
        result = detection_pipeline.process_image(image_path)
        
        for detection, gt in zip(result['measurements'], gt_data['zones']):
            pred_diameter = detection['diameter_mm']
            actual_diameter = gt['diameter_mm']
            
            # Calculate error
            error = abs(pred_diameter - actual_diameter)
            errors.append(error)
            
            # Classification comparison
            pred_class = detection['classification']['status']
            actual_class = gt['classification']
            
            predictions.append(pred_class)
            ground_truths.append(actual_class)
    
    # Calculate metrics
    mae = np.mean(errors)
    rmse = np.sqrt(np.mean(np.array(errors)**2))
    
    conf_matrix = confusion_matrix(ground_truths, predictions)
    class_accuracy = accuracy_score(ground_truths, predictions)
    
    report = {
        'MAE': mae,
        'RMSE': rmse,
        'Classification_Accuracy': class_accuracy * 100,
        'Confusion_Matrix': conf_matrix,
        'Total_Samples': len(errors),
        'Error_Distribution': {
            '<0.5mm': sum(e < 0.5 for e in errors),
            '0.5-1.0mm': sum(0.5 <= e < 1.0 for e in errors),
            '1.0-2.0mm': sum(1.0 <= e < 2.0 for e in errors),
            '>2.0mm': sum(e >= 2.0 for e in errors)
        }
    }
    
    return report
```

### Acceptance Criteria

**Critical Requirements:**
- ✅ MAE < 2.0 mm (CLSI tolerance)
- ✅ Classification Accuracy > 90%
- ✅ Processing time < 5 seconds per image

**Optional Targets:**
- 🎯 MAE < 1.0 mm (optimal)
- 🎯 Classification Accuracy > 95%
- 🎯 Processing time < 2 seconds

### Expected Results (Based on Training Performance)
Target Performance yang Diharapkan

Berdasarkan studi literatur dan benchmark model serupa:
- **mAP@0.5:** Target minimal 70-80%
- **Precision:** Target minimal 80-85%
- **Recall:** Target minimal 75-80%

**Target Validation Metrics:**
- **MAE:** Target <2.0 mm (standar CLSI)
- **RMSE:** Target <2.5 mm
- **Classification Accuracy:** Target minimal 85-90
---

## Summary & Conclusion
Ringkasan Proposal Desain

Proposal desain sistem object detection ini mencakup rencana:

📋 **Konversi Model:** PyTorch → TFLite (target 75% size reduction)  
📋 **Perhitungan Diameter:** Pixel-to-metric dengan kalibrasi petri dish  
📋 **Post-Processing:** Confidence filter, NMS, spatial validation  
📋 **Integrasi:** Interface terstandar dengan homography dan database modules  
📋 **Validasi:** Protokol testing dengan metrik MAE, RMSE, Classification Accuracy  

**Kontribusi yang Akan Dikembangkan:**
- Deep learning model deployment (YOLOv9 dengan transfer learning)
- Algoritma pengukuran diameter zona hambat
- Integrasi klasifikasi CLSI
- Quality assurance melalui post-processing pipeline

**Target Performance yang Diharapkan:**
- Akurasi klasifikasi: Target 85-90%
- Error pengukuran: Target <2mm (clinical acceptable)
- Kecepatan inferensi: Target <5 detik per gambar
- Ukuran model: Target <40MB (untuk mobile deployment)

**Metodologi yang Akan Digunakan:**
1. **Data Collection:** Pengumpulan dataset antibiogram dari laboratorium mikrobiologi
2. **Data Annotation:** Pelabelan manual zona hambat dan cakram antibiotik
3. **Model Training:** Transfer learning dari pretrained YOLOv9-GELAN-C
4. **Optimization:** Quantization dan konversi ke TFLite
5. **Integration:** Integrasi dengan modul homography dan database
6. **Validation:** Evaluasi performa dengan ground truth measurement

**Timeline Pengembangan (Estimasi):**
- Minggu 1-2: Dataset preparation dan annotation
- Minggu 3-4: Model training dan optimization
- Minggu 5-6: Integration dengan komponen lain
- Minggu 7-8: Testing, validation, dan fine-tuning

---

**File ini merupakan draft proposal untuk BAB 3 Tugas Akhir.**  
Konten bersifat rencana/desain yang akan diimplementasikan, bukan hasil final.  
Silakan tambahkan diagram/gambar pendukung dan sesuaikan dengan format laporan

---

## 3.7 Desain Basis Data (Database Design)

### 3.7.1 Tujuan dan Requirement Database

Sistem database dirancang untuk menyimpan seluruh data hasil pengujian resistensi antibiotik secara lokal pada perangkat mobile (SQLite). Database harus mampu:

1. **Menyimpan Riwayat Pengujian:** Mencatat setiap tes yang dilakukan termasuk metadata lengkap
2. **Mendukung Traceability:** Memungkinkan penelusuran hasil tes untuk audit dan validasi
3. **Visualisasi Tren:** Menyediakan data untuk grafik statistik resistensi bakteri
4. **Ekspor Data:** Mendukung export ke format CSV/Excel untuk pelaporan eksternal
5. **Integritas Data:** Menjamin konsistensi data melalui constraint dan foreign keys

### 3.7.2 Entity Relationship Diagram (ERD)

```

      TEST_SESSIONS      

 PK: session_id          
     created_at          
     image_path          
     corrected_image_path
     bacteria_species    
     calibration_ratio     pixel_per_mm dari homografi
     petri_diameter_px   
     status                pending/validated/rejected

            
             1:N
            

    ZONE_DETECTIONS      

 PK: detection_id        
 FK: session_id          
     antibiotic_code       CIP, AMP, dll
     antibiotic_name     
     diameter_mm_rounded   CLSI standard (0.5mm)
     resistance_status     R/I/S
     confidence_score    
     detection_method      hough/yolov7/yolov9
     is_valid            

            
             N:1
            

   CLSI_BREAKPOINTS        Tabel Referensi (Read-Only)

 PK: breakpoint_id       
     antibiotic_code     
     bacteria_genus      
     resistant_max_mm       nilai ini = Resistant
     intermediate_max_mm   nilai antara = Intermediate
     susceptible_min_mm     nilai ini = Susceptible

```

### 3.7.3 Rencana Implementasi Schema

**Pseudocode untuk Inisialisasi Database:**
```pseudocode
FUNCTION initialize_database():
    # Buat tabel TEST_SESSIONS
    CREATE TABLE TEST_SESSIONS (
        session_id: INTEGER PRIMARY KEY AUTO_INCREMENT,
        created_at: DATETIME DEFAULT NOW,
        image_path: TEXT REQUIRED,
        bacteria_species: TEXT,
        calibration_ratio: REAL CHECK > 0,
        status: TEXT CHECK IN ('pending', 'validated')
    )
    
    # Buat tabel ZONE_DETECTIONS
    CREATE TABLE ZONE_DETECTIONS (
        detection_id: INTEGER PRIMARY KEY,
        session_id: INTEGER FOREIGN KEY  TEST_SESSIONS,
        antibiotic_code: TEXT REQUIRED,
        diameter_mm_rounded: REAL,
        resistance_status: TEXT CHECK IN ('R', 'I', 'S'),
        detection_method: TEXT CHECK IN ('hough', 'yolov7', 'yolov9')
    )
    
    # Buat tabel CLSI_BREAKPOINTS
    CREATE TABLE CLSI_BREAKPOINTS (
        antibiotic_code: TEXT,
        bacteria_genus: TEXT,
        resistant_max_mm: REAL,
        intermediate_max_mm: REAL,
        susceptible_min_mm: REAL,
        UNIQUE(antibiotic_code, bacteria_genus)
    )
    
    # Populate data CLSI standar
    INSERT_CLSI_STANDARDS()
```

### 3.7.4 Rencana Query Pattern

**1. Simpan Hasil Tes Lengkap:**
```pseudocode
FUNCTION save_test_result(session_data, detections_list):
    BEGIN TRANSACTION
    
    # Insert session
    session_id = INSERT INTO TEST_SESSIONS(
        image_path, bacteria_species, calibration_ratio
    ) VALUES (
        session_data.image_path,
        session_data.bacteria,
        session_data.px_per_mm
    )
    
    # Insert semua deteksi
    FOR EACH detection IN detections_list:
        INSERT INTO ZONE_DETECTIONS(
            session_id, antibiotic_code, diameter_mm_rounded,
            resistance_status, detection_method
        ) VALUES (
            session_id,
            detection.antibiotic,
            detection.diameter,
            detection.status,
            detection.method
        )
    
    COMMIT TRANSACTION
    RETURN session_id
```

**2. Klasifikasi Otomatis dengan CLSI:**
```pseudocode
FUNCTION classify_by_clsi(diameter_mm, antibiotic_code, bacteria_genus):
    # Query breakpoint dari database
    breakpoint = SELECT * FROM CLSI_BREAKPOINTS
                 WHERE antibiotic_code = ? AND bacteria_genus = ?
    
    # Klasifikasi berdasarkan diameter
    IF diameter_mm <= breakpoint.resistant_max_mm:
        RETURN 'R'  # Resistant
    ELSE IF diameter_mm <= breakpoint.intermediate_max_mm:
        RETURN 'I'  # Intermediate
    ELSE:
        RETURN 'S'  # Susceptible
```

**3. Query untuk Grafik Tren Resistensi (30 Hari Terakhir):**
```pseudocode
FUNCTION get_resistance_trend(days=30):
    QUERY = """
        SELECT 
            DATE(ts.created_at) AS test_date,
            zd.antibiotic_code,
            COUNT(*) AS total_tests,
            SUM(CASE WHEN zd.resistance_status = 'R' THEN 1 ELSE 0 END) * 100.0 
                / COUNT(*) AS resistance_percentage
        FROM ZONE_DETECTIONS zd
        JOIN TEST_SESSIONS ts ON zd.session_id = ts.session_id
        WHERE ts.created_at >= DATE('now', '-{days} days')
        GROUP BY test_date, zd.antibiotic_code
        ORDER BY test_date ASC
    """
    
    results = EXECUTE(QUERY)
    RETURN results
```

### 3.7.5 Strategi Data Integrity

**Validasi Data Sebelum Insert:**
```pseudocode
FUNCTION validate_detection_data(detection):
    # Validasi range diameter
    IF detection.diameter_mm < 0 OR detection.diameter_mm > 100:
        RAISE ERROR "Invalid diameter range"
    
    # Validasi confidence score
    IF detection.confidence_score < 0 OR detection.confidence_score > 1:
        RAISE ERROR "Invalid confidence score"
    
    # Validasi consistency dengan CLSI
    expected_status = classify_by_clsi(
        detection.diameter_mm, 
        detection.antibiotic_code,
        detection.bacteria_genus
    )
    
    IF detection.resistance_status != expected_status:
        LOG WARNING "Resistance status mismatch"
        detection.is_valid = FALSE
    
    RETURN TRUE
```

**Transaction Management:**
```pseudocode
FUNCTION save_with_rollback(data):
    BEGIN TRANSACTION
    
    TRY:
        # Insert data
        INSERT_DATA(data)
        
        # Validasi consistency
        IF NOT validate_database_integrity():
            RAISE ERROR "Data integrity check failed"
        
        COMMIT TRANSACTION
        
    CATCH Exception AS e:
        ROLLBACK TRANSACTION
        LOG ERROR e
        RAISE ERROR "Failed to save data"
```

---

## 3.8 Integrasi Circle Detection dengan Sistem Keseluruhan

### 3.8.1 Interface dengan Modul Homografi (Input)

**Data Contract dari Homografi ke Circle Detection:**
```pseudocode
STRUCTURE HomographyOutput:
    corrected_image: ImageArray[640x640x3]  # RGB image
    calibration_ratio: Float                # pixel_per_mm
    petri_diameter_px: Integer              # Detected petri diameter
    transformation_matrix: Matrix[3x3]      # Homography matrix
    success: Boolean
    error_message: String (optional)

FUNCTION receive_from_homography(homography_output):
    IF NOT homography_output.success:
        LOG ERROR homography_output.error_message
        RETURN NULL
    
    # Validasi calibration
    IF homography_output.calibration_ratio <= 0:
        RAISE ERROR "Invalid calibration ratio"
    
    # Simpan metadata untuk database
    session_metadata = {
        'calibration_ratio': homography_output.calibration_ratio,
        'petri_diameter_px': homography_output.petri_diameter_px
    }
    
    # Teruskan gambar ke detection engine
    RETURN homography_output.corrected_image, session_metadata
```

### 3.8.2 Interface dengan Database Module (Output)

**Data Contract dari Circle Detection ke Database:**
```pseudocode
STRUCTURE DetectionResult:
    session_data: {
        image_path: String,
        bacteria_species: String,
        calibration_ratio: Float,
        detection_method: String  # 'hough'/'yolov7'/'yolov9'
    }
    
    detections: List[{
        antibiotic_code: String,      # e.g., "CIP"
        antibiotic_name: String,      # e.g., "Ciprofloxacin"
        diameter_mm_rounded: Float,   # CLSI standard (0.5mm)
        resistance_status: String,    # R/I/S
        confidence_score: Float       # 0-1 (untuk deep learning)
    }]

FUNCTION send_to_database(detection_result):
    # Validasi sebelum kirim
    FOR EACH detection IN detection_result.detections:
        IF NOT validate_detection_data(detection):
            LOG WARNING "Invalid detection data"
            detection.is_valid = FALSE
    
    # Kirim ke database module
    session_id = database.save_test_result(
        detection_result.session_data,
        detection_result.detections
    )
    
    RETURN session_id
```

---

## 3.9 Timeline dan Milestone Pengembangan

### Fase 1: Persiapan Data (Minggu 1-2)
- [ ] Pengumpulan dataset cawan petri dari laboratorium
- [ ] Anotasi manual zona hambat (minimum 300 gambar)
- [ ] Split dataset: 80% training, 20% validation
- [ ] Setup development environment (Python, PyTorch, OpenCV)

### Fase 2: Implementasi Baseline - Hough Transform (Minggu 2-3)
- [ ] Implementasi algoritma Hough Circle Detection
- [ ] Tuning parameter untuk deteksi zona hambat
- [ ] Evaluasi akurasi pada validation set
- [ ] Dokumentasi kelebihan dan keterbatasan

### Fase 3: Training YOLOv7 (Minggu 3-4)
- [ ] Setup training pipeline dengan transfer learning
- [ ] Training model (estimasi 6-8 jam dengan GPU)
- [ ] Evaluasi dan fine-tuning hyperparameter
- [ ] Konversi model ke TFLite

### Fase 4: Training YOLOv9 (Minggu 4-5)
- [ ] Setup YOLOv9-GELAN architecture
- [ ] Training dengan augmentasi advanced
- [ ] Perbandingan performa vs YOLOv7
- [ ] Konversi dan optimasi model

### Fase 5: Evaluasi Komparatif (Minggu 5-6)
- [ ] Testing ketiga metode pada dataset yang sama
- [ ] Perhitungan metrik: Precision, Recall, mAP, MAE
- [ ] Analisis trade-off akurasi vs kecepatan
- [ ] Pemilihan metode final berdasarkan hasil

### Fase 6: Implementasi Database (Minggu 6-7)
- [ ] Implementasi schema database SQLite
- [ ] Pembuatan query patterns
- [ ] Integrasi dengan hasil deteksi
- [ ] Testing data integrity dan transaction management

### Fase 7: Integration Testing (Minggu 7-8)
- [ ] Integrasi dengan modul homografi (Kolega 1)
- [ ] Integrasi dengan UI/UX (Kolega 2)
- [ ] End-to-end testing full pipeline
- [ ] Bug fixing dan optimasi

### Fase 8: Validasi Akhir (Minggu 8-9)
- [ ] Validasi dengan ground truth dari laboran ahli
- [ ] Dokumentasi hasil evaluasi
- [ ] Persiapan presentasi dan laporan akhir

---

## Referensi Tambahan untuk Proposal

**Pustaka yang Akan Digunakan:**

1. **Deep Learning Framework:**
   - PyTorch 2.0+ untuk training YOLOv7/YOLOv9
   - TensorFlow Lite untuk mobile deployment

2. **Computer Vision:**
   - OpenCV 4.8+ untuk Hough Transform dan preprocessing
   - Pillow untuk manipulasi gambar

3. **Database:**
   - SQLite3 (built-in Python) untuk local storage
   - Pandas untuk data export ke CSV

4. **Mobile Development:**
   - Flutter/React Native (belum ditentukan)
   - TFLite runtime untuk inferensi on-device

5. **Standar Medis:**
   - CLSI M100-S33 (2023) untuk breakpoint interpretasi
   - EUCAST Guidelines v13.0 (2023) sebagai referensi alternatif

---

**Catatan Penting untuk Proposal:**

Dokumen ini merupakan rancangan sistem yang akan diimplementasikan. Semua pseudocode, diagram, dan spesifikasi teknis bersifat **proposal** yang akan disesuaikan selama fase pengembangan berdasarkan hasil eksperimen dan evaluasi. Metodologi yang dipilih (Hough/YOLOv7/YOLOv9) akan ditentukan berdasarkan hasil perbandingan empiris pada validation dataset.

---

**Akhir Dokumen Proposal BAB 3 - Circle Detection & Database**

