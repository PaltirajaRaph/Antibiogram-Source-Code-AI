# Dataset Exploration Snapshot

Date run: 15 Nov 2025
Command: `python scripts/dataset_exploration.py --samples 10 --max-xml 400`

## Label Classification Split (`dataset/label_classification`)
- **Total labels:** 90+
- **Largest classes:** `AK 30` (1328 imgs), `SXT 25` (1317), `CN 10` (1226), `CIP 5` (1219), `TOB 10` (1108).
- **Tail labels:** Several folders such as `OX 1`, `P 1`, `DA 2` contain fewer than 50 crops → expect class imbalance.
- **Augmentation pattern:** Suffix `_r0..r19` indicates rotated/augmented patches per base image, which we can leverage for few-shot labels.
- **Visual sanity check:** See `outputs/label_samples.jpg` for 10 randomly selected label crops.

## Object Detection Split (`dataset/object_detection`)
- **XML files parsed:** 291 (full set).
- **Classes:** `plate`, `ab disk`, `inhibition zone` (counts: 228 / 1691 / 1644).
- **Image resolution:** mean ≈ 2200×2127 px, so downscaling before modeling may be necessary.
- **Median bounding box diameters:** ab-disk ≈ 136 px, inhibition zone ≈ 401 px, plate ≈ 1928 px.
- **Sample boards:** `outputs/object_samples.jpg` contains 10 random plates for qualitative review.

## Files Produced
| Artifact | Purpose |
| --- | --- |
| `outputs/label_counts.csv` | Per-label image counts for imbalance analysis. |
| `outputs/object_detection_stats.json` | Aggregated object-detection stats (class counts, box sizes). |
| `outputs/label_samples.jpg` | quick glance grid for the classification crops. |
| `outputs/object_samples.jpg` | quick glance grid for annotated plates. |

## Next Ideas
1. Use `label_counts.csv` to design a stratified sampling strategy when training disk-label classifiers.
2. Convert Pascal VOC to YOLO/COCO for modern detectors; median box sizes help pick anchor priors.
3. Record pixel-to-mm scaling by sampling disk diameters (6 mm) → use for zone-to-mm conversion in the prototype.
