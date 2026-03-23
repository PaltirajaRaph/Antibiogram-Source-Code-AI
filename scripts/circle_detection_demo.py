"""Simple circle-detection baseline on the antibiogram dataset.

Usage:
    python scripts/circle_detection_demo.py --xml dataset/object_detection/2012-01-06_01.xml

The script will:
1. Parse a Pascal VOC XML file.
2. Grab the first antibiotic disk and inhibition zone pair.
3. Run a Hough Circle detector over the inhibition ROI.
4. Estimate the inhibition diameter in mm using the known 6 mm disk size.
5. Save an annotated visualization under outputs/circle_demo_<image>.jpg
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple
import xml.etree.ElementTree as ET

import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "outputs"

DISK_DIAMETER_MM = 6.0  # Kirby-Bauer standard


def to_int(text: str) -> int:
    return int(float(text))


@dataclass
class Box:
    label: str
    xmin: int
    ymin: int
    xmax: int
    ymax: int

    @property
    def width(self) -> int:
        return self.xmax - self.xmin

    @property
    def height(self) -> int:
        return self.ymax - self.ymin

    @property
    def center(self) -> Tuple[int, int]:
        return (self.xmin + self.width // 2, self.ymin + self.height // 2)

    @property
    def area(self) -> int:
        return self.width * self.height


@dataclass
class DetectionResult:
    circle_center: Tuple[int, int]
    radius_px: float
    diameter_mm: float
    mm_per_px: float


def parse_boxes(xml_path: Path) -> list[Box]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    boxes: list[Box] = []
    for obj in root.findall("object"):
        label = obj.findtext("name", default="")
        bnd = obj.find("bndbox")
        if bnd is None:
            continue
        boxes.append(
            Box(
                label=label,
                xmin=to_int(bnd.findtext("xmin", "0")),
                ymin=to_int(bnd.findtext("ymin", "0")),
                xmax=to_int(bnd.findtext("xmax", "0")),
                ymax=to_int(bnd.findtext("ymax", "0")),
            )
        )
    return boxes


def contains(box: Box, point: Tuple[int, int]) -> bool:
    x, y = point
    return box.xmin <= x <= box.xmax and box.ymin <= y <= box.ymax


def find_pair(boxes: list[Box]) -> Tuple[Box, Box]:
    disks = [b for b in boxes if b.label == "ab disk"]
    zones = [b for b in boxes if b.label == "inhibition zone"]
    if not disks or not zones:
        raise ValueError("XML must contain at least one ab disk and inhibition zone")

    best_pair: Optional[Tuple[Box, Box, float]] = None
    for disk in disks:
        for zone in zones:
            if contains(zone, disk.center):
                ratio = zone.area / max(disk.area, 1)
                if best_pair is None or ratio > best_pair[2]:
                    best_pair = (disk, zone, ratio)

    if best_pair is not None and best_pair[2] > 1.5:
        return best_pair[0], best_pair[1]

    zone = max(zones, key=lambda z: z.area)

    def dist_to_zone(d: Box) -> float:
        dx = d.center[0] - zone.center[0]
        dy = d.center[1] - zone.center[1]
        return math.hypot(dx, dy)

    disk = min(disks, key=dist_to_zone)
    return disk, zone


def detect_circle(gray_roi: np.ndarray) -> Optional[Tuple[int, int, float]]:
    # blur and equalize to stabilize the edge response
    blur = cv2.GaussianBlur(gray_roi, (9, 9), 2)
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=gray_roi.shape[0] // 4,
        param1=80,
        param2=40,
        minRadius=int(min(gray_roi.shape) * 0.10),
        maxRadius=int(max(gray_roi.shape) * 0.6),
    )
    if circles is None:
        return None
    circles = np.uint16(np.around(circles))
    best = circles[0][0]
    return int(best[0]), int(best[1]), float(best[2])


def run_demo(xml_path: Path) -> DetectionResult:
    image_path = xml_path.with_suffix(".jpg")
    if not image_path.exists():
        raise FileNotFoundError(f"Missing paired image for {xml_path.name}")
    img = cv2.imread(str(image_path))
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    boxes = parse_boxes(xml_path)
    disk_box, zone_box = find_pair(boxes)

    roi = img_rgb[zone_box.ymin:zone_box.ymax, zone_box.xmin:zone_box.xmax]
    if roi.size == 0:
        raise ValueError("Empty ROI extracted from inhibition zone")
    gray_roi = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)

    hough = detect_circle(gray_roi)
    if hough is not None:
        cx, cy, radius = hough
        circle_center = (zone_box.xmin + cx, zone_box.ymin + cy)
        radius_px = radius
    else:
        # fallback: use bounding box radius
        circle_center = zone_box.center
        radius_px = max(zone_box.width, zone_box.height) / 2

    disk_px = (disk_box.width + disk_box.height) / 2
    mm_per_px = DISK_DIAMETER_MM / disk_px
    diameter_mm = 2 * radius_px * mm_per_px

    annotate = img_rgb.copy()
    cv2.rectangle(annotate, (disk_box.xmin, disk_box.ymin), (disk_box.xmax, disk_box.ymax), (255, 0, 0), 3)
    cv2.rectangle(annotate, (zone_box.xmin, zone_box.ymin), (zone_box.xmax, zone_box.ymax), (0, 255, 0), 3)
    cv2.circle(annotate, circle_center, int(radius_px), (255, 255, 0), 4)
    cv2.putText(
        annotate,
        f"Zone ≈ {diameter_mm:.1f} mm",
        (circle_center[0] + 10, circle_center[1]),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2,
        cv2.LINE_AA,
    )

    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    out_path = OUTPUT_DIR / f"circle_demo_{image_path.stem}.jpg"
    cv2.imwrite(str(out_path), cv2.cvtColor(annotate, cv2.COLOR_RGB2BGR))
    print(f"Saved visualization to {out_path.relative_to(BASE_DIR)}")

    return DetectionResult(circle_center, radius_px, diameter_mm, mm_per_px)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", required=True, help="Path to a Pascal VOC xml annotation")
    args = parser.parse_args()
    result = run_demo(BASE_DIR / args.xml)
    print(f"Estimated inhibition diameter: {result.diameter_mm:.2f} mm")
    print(f"Pixels-to-mm: {result.mm_per_px:.4f} mm/px")


if __name__ == "__main__":
    main()
