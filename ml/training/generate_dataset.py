import argparse
import csv
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Any

import cv2
import numpy as np

# Ensure project root and backend package are in python path
_project_root = Path(__file__).resolve().parent.parent.parent
for p in [_project_root, _project_root / "backend"]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from app.ml.feature_extractor import ImageFeatureExtractor
from ml.training.degradations import ImageDegradationEngine
from ml.training.synthetic_sources import SyntheticSourceGenerator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("dataset_generator")


def generate_dataset(
    num_sources: int = 30,
    test_ratio: float = 0.20,
    seed: int = 42,
    base_dir: Path = None,
) -> Dict[str, Any]:
    """
    Orchestrates end-to-end dataset generation with zero data leakage:
    1. Generates clean base images.
    2. Splits base source IDs into disjoint train/test groups.
    3. Generates multi-severity controlled degradations.
    4. Computes CV feature vectors for every sample.
    5. Saves images, manifest.csv, and manifest.json.
    """
    if base_dir is None:
        base_dir = _project_root / "ml" / "datasets"

    base_sources_dir = base_dir / "base_sources"
    processed_dir = base_dir / "processed"
    
    rng = np.random.RandomState(seed)

    logger.info(f"Generating {num_sources} clean base images with seed {seed}...")
    source_paths = SyntheticSourceGenerator.generate_source_suite(
        output_dir=base_sources_dir,
        num_sources=num_sources,
        seed=seed
    )

    # -------------------------------------------------------------
    # ANTI-LEAKAGE: Disjoint Source-Level Split
    # -------------------------------------------------------------
    source_ids = [p.stem for p in source_paths]
    shuffled_sources = source_ids.copy()
    rng.shuffle(shuffled_sources)

    num_test_sources = max(1, int(round(num_sources * test_ratio)))
    test_source_set = set(shuffled_sources[:num_test_sources])
    train_source_set = set(shuffled_sources[num_test_sources:])

    logger.info(f"Split completed: {len(train_source_set)} train source scenes, {len(test_source_set)} test source scenes.")
    assert len(train_source_set.intersection(test_source_set)) == 0, "Data leakage detected: train and test share source scenes!"

    categories = [
        "clean",
        "blur",
        "underexposure",
        "overexposure",
        "noise",
        "severe_degradation"
    ]
    severities = ["low", "medium", "high"]

    manifest_records = []
    sample_counter = 0

    for source_path in source_paths:
        source_id = source_path.stem
        split = "test" if source_id in test_source_set else "train"
        base_img = cv2.imread(str(source_path))

        for category in categories:
            if category == "clean":
                target_severities = ["none"]
            else:
                target_severities = severities

            for severity in target_severities:
                sample_counter += 1
                sample_id = f"sample_{sample_counter:05d}"
                
                # Apply transformation
                trans_img, params, quality_label, quality_score = ImageDegradationEngine.apply_transformation(
                    img=base_img,
                    transformation_type=category,
                    severity=severity,
                    rng=rng
                )

                # Save processed image
                target_folder = processed_dir / split / category
                target_folder.mkdir(parents=True, exist_ok=True)
                
                img_filename = f"{sample_id}_{source_id}_{category}_{severity}.png"
                img_path = target_folder / img_filename
                cv2.imwrite(str(img_path), trans_img)

                # Extract CV features
                features = ImageFeatureExtractor.extract_features(trans_img)
                feature_dict = features.to_dict()

                # Build relative or absolute path safely
                try:
                    rel_file_path = str(img_path.relative_to(_project_root)).replace("\\", "/")
                except ValueError:
                    rel_file_path = str(img_path.relative_to(base_dir)).replace("\\", "/")

                # Build record
                record = {
                    "sample_id": sample_id,
                    "source_id": source_id,
                    "split": split,
                    "category": category,
                    "severity": severity,
                    "quality_label": quality_label,
                    "quality_score": quality_score,
                    "parameters": json.dumps(params),
                    "file_path": rel_file_path,
                    **feature_dict
                }
                manifest_records.append(record)

    # -------------------------------------------------------------
    # Save Manifest Files
    # -------------------------------------------------------------
    manifest_csv_path = base_dir / "manifest.csv"
    manifest_json_path = base_dir / "manifest.json"
    summary_json_path = base_dir / "dataset_summary.json"

    if manifest_records:
        # Write CSV
        with open(manifest_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest_records[0].keys()))
            writer.writeheader()
            writer.writerows(manifest_records)

        # Write JSON
        with open(manifest_json_path, "w", encoding="utf-8") as f:
            json.dump(manifest_records, f, indent=2)

    # Summary statistics
    train_count = sum(1 for r in manifest_records if r["split"] == "train")
    test_count = sum(1 for r in manifest_records if r["split"] == "test")
    
    category_counts = {}
    for r in manifest_records:
        cat = r["category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    try:
        csv_rel = str(manifest_csv_path.relative_to(_project_root)).replace("\\", "/")
        json_rel = str(manifest_json_path.relative_to(_project_root)).replace("\\", "/")
    except ValueError:
        csv_rel = str(manifest_csv_path.relative_to(base_dir)).replace("\\", "/")
        json_rel = str(manifest_json_path.relative_to(base_dir)).replace("\\", "/")

    summary = {
        "total_samples": len(manifest_records),
        "train_samples": train_count,
        "test_samples": test_count,
        "num_source_scenes": num_sources,
        "train_source_scenes": len(train_source_set),
        "test_source_scenes": len(test_source_set),
        "random_seed": seed,
        "category_distribution": category_counts,
        "manifest_csv": csv_rel,
        "manifest_json": json_rel,
    }

    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info(f"Dataset generated successfully! Total: {len(manifest_records)} samples (Train: {train_count}, Test: {test_count})")
    return summary


def main():
    parser = argparse.ArgumentParser(description="VisionGuard AI Dataset Generation Pipeline")
    parser.add_argument("--sources", type=int, default=30, help="Number of distinct source scenes to generate")
    parser.add_argument("--test-ratio", type=float, default=0.20, help="Ratio of source scenes reserved for test set")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    args = parser.parse_args()

    summary = generate_dataset(
        num_sources=args.sources,
        test_ratio=args.test_ratio,
        seed=args.seed
    )
    print("\n" + "="*50)
    print("DATASET GENERATION SUMMARY")
    print("="*50)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
