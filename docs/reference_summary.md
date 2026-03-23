# Reference Exploration

This document captures the most actionable insights from the papers suggested for the capstone project. Each summary highlights the data, methods, evaluation focus, and takeaways that can influence our dataset exploration and prototype modeling.

## [1] Pascucci et al., 2021 — *AI-based mobile application to fight antibiotic resistance* ([Nature Communications](https://www.nature.com/articles/s41467-021-21187-3))
- **Problem & Context:** Automates Kirby–Bauer disk diffusion reading entirely on an Android device for low-resource settings.
- **Pipeline:** (1) Guided mobile capture → (2) C++/OpenCV image processing (plate crop via GrabCut, SWITCH radial profile measurement) → (3) TensorFlow CNN for disk-label OCR → (4) Offline expert system for EUCAST-based interpretation.
- **Performance:** Agreement ≥90% with clinical gold standards; automatic reading <2 s on low-end phones, reducing inter-operator variance.
- **Relevance:** Provides a blueprint for mobile-first UX, sensor guidance (gyroscope, framing), and an interpretable pipeline that mixes classical CV (radial intensity profiles) with lightweight ML. Their open-source IP library can inspire our preprocessing stack.

## [2] Li et al., 2024 — *Bacterial Inhibition Zone Recognition Method Based on YOLO* ([IEEE PRAI](https://doi.org/10.1109/PRAI62207.2024.10826919))
- **Problem & Context:** Detect Petri dish, antibiotic disks, and inhibition zones using YOLO variants to automate susceptibility readings.
- **Method:** Fine-tunes YOLO (best-performing YOLov9) on custom labels, then uses OpenCV post-processing to convert detections into diameters; wraps the workflow into a mobile app.
- **Key Findings:** YOLov9 achieved the best precision/recall across three classes and produced diameter estimates accurate enough for downstream efficacy assessment (per Semantic Scholar abstract).
- **Relevance:** Confirms that single-stage detectors can handle the dense layout of antibiograms and that lightweight post-processing (masking + OpenCV measurement) suffices once bounding boxes are reliable.

## [3] Nguyen et al., 2025 — *Evaluating Deep Learning Models for Object Detection in Kirby-Bauer Test Result Images* ([Open Bioinformatics Journal](https://openbioinformaticsjournal.com/VOLUME/18/ELOCATOR/e18750362370483/FULLTEXT/))
- **Dataset:** 291 annotated Kirby–Bauer plates (plates, disks, inhibition zones, labels) from Hue University Hospital; Pascal VOC format.
- **Models Compared:** Faster R-CNN (ResNet-50/101) vs. RetinaNet (ResNet-50) + MobileNetV2 for disk-label classification.
- **Results:** Faster R-CNN ResNet-101 reaches mAP 0.962 and recall 0.972, outperforming RetinaNet especially on small zones; inference <1 s/image on ResNet-50. Automated measurements achieved 99% agreement with CLSI susceptibility classes.
- **Relevance:** Offers concrete baselines for multi-task detection (plate/disc/zone) and shows how to convert bounding boxes to clinical decisions. Their Pascal VOC annotations match our dataset format, easing transfer learning.

## [4] Sunanda & Ramesh Babu, 2025 — *Accurate Zone of Inhibition Measurement for Rapid Antimicrobial Susceptibility Testing* ([Biomedical Signal Processing & Control](https://doi.org/10.1016/j.bspc.2025.107884))
- **Availability:** Full text is gated, but CrossRef metadata plus the title indicate a focus on precision measurement workflows.
- **Inferred Contributions:** Likely refines zone measurement accuracy via improved segmentation/edge detection (referenced works include Canny edges, hue-contrast, and mobile AST apps). Emphasizes rapid AST, integration with mobile apps (citing PalAST, ColTapp), and comparative evaluation against CLSI standards.
- **Actionable Idea:** Prioritize robust geometric calibration (pixel-to-mm via known disk diameter) and investigate hybrid classical+ML edge tracing to minimize measurement error.

## [5] Yu et al., 2025 — *AI-driven Identification and Analysis of Inhibition Zones in Disk Diffusion Tests with the Hue Contrast Method* ([Microchemical Journal](https://www.sciencedirect.com/science/article/pii/S0026265X24025724))
- **System Overview:** Smartphone capture → Roboflow labeling → YOLOv7 for disk/text detection → competing contour extractors (Hough vs. hue-contrast).
- **Findings:** Hue-contrast contouring achieved 88% success for inhibition zones vs. 54–82% for Hough transforms; YOLOv7 detected disk labels at ≥98% accuracy. Mean measurement error stayed within ±1.5 mm relative to manual readings.
- **Deployment:** Cloud analysis + LINE chatbot reporting demonstrates how to close the loop from capture to clinician notification.
- **Relevance:** Suggests using color-space separation (HSV hue) when grayscale contrast is low, and showcases an end-to-end workflow blending on-device capture with cloud inference.

---
### Cross-cutting Observations
1. **Imaging discipline matters** — All systems stress guided capture (fixtures, gyroscope, contrast aids) to simplify downstream algorithms. We should document similar guardrails.
2. **Hybrid pipelines win** — Classical CV (radial profiles, hue segmentation, Hough) combined with detectors (YOLO/Faster R-CNN) reduces compute versus pure deep learning.
3. **Label granularity** — Successful studies annotate plates, antibiotic disks, inhibition zones, and text labels separately, enabling modular models (detectors + OCR + expert rules).
4. **Clinical alignment** — Measurements are always converted to CLSI/EUCAST S/I/R classes; even exploratory models should at least log estimated diameters + potential class thresholds.

These notes will fuel both the dataset exploration narrative and the design of our quick baseline model.
