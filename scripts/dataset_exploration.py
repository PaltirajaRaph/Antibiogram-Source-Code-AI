"""Quick dataset exploration for the antibiotic resistance capstone.

Outputs:
- outputs/label_counts.csv : per-label image counts for the classification dataset.
- outputs/object_detection_stats.json : aggregated statistics across Pascal VOC annotations.
- outputs/label_samples.jpg / outputs/object_samples.jpg : visual grids for sanity checks.

Run:
    python scripts/dataset_exploration.py --samples 12
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET

BASE_DIR = Path(__file__).resolve().parents[1]
LABEL_DIR = BASE_DIR / "dataset" / "label_classification"
OBJ_DIR = BASE_DIR / "dataset" / "object_detection"
OUTPUT_DIR = BASE_DIR / "outputs"


def ensure_output_dir() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def pick_samples(paths: List[Path], k: int) -> List[Path]:
    if not paths:
        return []
    if len(paths) <= k:
        return paths
    return random.sample(paths, k)


def load_image(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is None:
        raise ValueError(f"Failed to read image: {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def grid_plot(images: List[Tuple[np.ndarray, str]], title: str, save_path: Path, cols: int = 4) -> None:
    if not images:
        return
    rows = int(np.ceil(len(images) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 3, rows * 3))
    axes = np.atleast_2d(axes)
    for ax in axes.ravel():
        ax.axis("off")
    for ax, (img, label) in zip(axes.ravel(), images):
        ax.imshow(img)
        ax.set_title(label, fontsize=8)
        ax.axis("off")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(save_path, dpi=200)
    plt.close(fig)


def analyze_label_split(sample_count: int) -> pd.DataFrame:
    label_rows = []
    sample_images: List[Tuple[np.ndarray, str]] = []
    for label_dir in sorted([p for p in LABEL_DIR.iterdir() if p.is_dir()]):
        images = sorted(label_dir.glob("*.jpg"))
        label_rows.append({
            "label": label_dir.name,
            "image_count": len(images)
        })
        samples = pick_samples(images, k=1)
        for sample in samples:
            sample_images.append((load_image(sample), label_dir.name))
    df = pd.DataFrame(label_rows).sort_values("image_count", ascending=False)
    df.to_csv(OUTPUT_DIR / "label_counts.csv", index=False)
    grid_plot(sample_images[:sample_count], "Label classification samples", OUTPUT_DIR / "label_samples.jpg")
    return df


def analyze_object_detection(sample_count: int, max_xml: int | None) -> Dict[str, float]:
    image_sizes: List[Tuple[int, int]] = []
    class_counts: Counter[str] = Counter()
    boxes_per_class: Dict[str, List[int]] = defaultdict(list)
    sample_images: List[Tuple[np.ndarray, str]] = []

    xml_files = sorted(OBJ_DIR.glob("*.xml"))
    if max_xml is not None:
        xml_files = xml_files[:max_xml]
    for xml_file in xml_files:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        size = root.find("size")
        if size is not None:
            w = int(size.findtext("width", default="0"))
            h = int(size.findtext("height", default="0"))
            image_sizes.append((w, h))
        for obj in root.findall("object"):
            label = obj.findtext("name", default="unknown")
            class_counts[label] += 1
            box = obj.find("bndbox")
            if box is not None:
                xmin = int(box.findtext("xmin", default="0"))
                ymin = int(box.findtext("ymin", default="0"))
                xmax = int(box.findtext("xmax", default="0"))
                ymax = int(box.findtext("ymax", default="0"))
                diameter = max(xmax - xmin, ymax - ymin)
                boxes_per_class[label].append(diameter)

    stats = {
        "num_xml": len(xml_files),
        "unique_classes": len(class_counts),
        "class_counts": class_counts,
        "image_sizes": image_sizes,
        "boxes_per_class": boxes_per_class,
    }

    # Save summary JSON-friendly
    json_ready = {
        "num_xml": stats["num_xml"],
        "unique_classes": stats["unique_classes"],
        "class_counts": dict(class_counts),
        "mean_width": np.mean([w for w, _ in image_sizes]) if image_sizes else None,
        "mean_height": np.mean([h for _, h in image_sizes]) if image_sizes else None,
        "median_box_diameter": {k: float(np.median(v)) for k, v in boxes_per_class.items() if v},
    }
    (OUTPUT_DIR / "object_detection_stats.json").write_text(json.dumps(json_ready, indent=2))

    # sample full images for visualization
    sample_xmls = pick_samples(xml_files, k=sample_count)
    for xml_file in sample_xmls:
        img_path = xml_file.with_suffix(".jpg")
        if img_path.exists():
            sample_images.append((load_image(img_path), img_path.name))
    grid_plot(sample_images, "Object detection samples", OUTPUT_DIR / "object_samples.jpg")
    return json_ready


def main() -> None:
    parser = argparse.ArgumentParser(description="Dataset exploration helper")
    parser.add_argument("--samples", type=int, default=8, help="number of sample images per grid")
    parser.add_argument("--max-xml", type=int, default=500, help="max xml files to parse for speed (None means all)")
    args = parser.parse_args()

    ensure_output_dir()
    if not LABEL_DIR.exists():
        raise FileNotFoundError(f"Missing label classification dir: {LABEL_DIR}")
    if not OBJ_DIR.exists():
        raise FileNotFoundError(f"Missing object detection dir: {OBJ_DIR}")

    label_df = analyze_label_split(sample_count=args.samples)
    max_xml = args.max_xml if args.max_xml > 0 else None
    obj_stats = analyze_object_detection(sample_count=args.samples, max_xml=max_xml)

    print("Label dataset summary (top 10 labels):")
    print(label_df.head(10))
    print("\nObject detection stats:")
    print(json.dumps(obj_stats, indent=2))


if __name__ == "__main__":
    main()
