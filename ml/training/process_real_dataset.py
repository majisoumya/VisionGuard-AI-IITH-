import json
import logging
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
import pandas as pd

# Add project root and backend package to sys.path
_project_root = Path(__file__).resolve().parent.parent.parent
for p in [_project_root, _project_root / "backend"]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from app.ml.feature_extractor import ImageFeatureExtractor, ImageFeatures

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("real_dataset_processor")


def extract_single_image(args: Tuple[str, float, str]) -> Optional[Dict[str, Any]]:
    """Worker function to extract features from a single real-world image."""
    img_filename, mos, img_dir_str = args
    img_path = Path(img_dir_str) / img_filename

    if not img_path.exists():
        return None

    try:
        features = ImageFeatureExtractor.extract_features(img_path)
        feat_dict = features.to_dict()

        # Continuous quality score scaled 0.0 to 100.0 from MOS
        quality_score = float(np.clip(mos * 100.0, 0.0, 100.0))

        lap = feat_dict["laplacian_variance"]
        noise = feat_dict["noise_estimate"]
        dark = feat_dict["dark_pixel_ratio"]
        bright = feat_dict["bright_pixel_ratio"]
        mean_b = feat_dict["mean_brightness"]

        # Calibrated multi-tier categorization for real-world natural benchmark images
        if (quality_score >= 50.0 and dark < 0.15 and bright < 0.15 and noise < 10.0) or (quality_score >= 60.0):
            quality_label = "Good"
            category = "clean"
            severity = "none"
        elif quality_score >= 35.0:
            quality_label = "Fair"
            category = "degraded"
            severity = "low"
        else:
            quality_label = "Poor"
            severity = "medium" if quality_score >= 20.0 else "high"
            
            # Determine primary physical defect driver based on feature thresholds
            if lap < 15.0 and feat_dict["tenengrad_gradient"] < 800.0:
                category = "blur"
            elif dark > 0.30 or mean_b < 25.0:
                category = "underexposure"
            elif bright > 0.25 or mean_b > 215.0:
                category = "overexposure"
            elif noise > 12.0:
                category = "noise"
            else:
                category = "severe_degradation"

        return {
            "sample_id": f"real_{Path(img_filename).stem}",
            "source_id": f"real_scene_{Path(img_filename).stem}",
            "category": category,
            "severity": severity,
            "quality_label": quality_label,
            "quality_score": round(quality_score, 2),
            "parameters": json.dumps({"dataset": "BIQ2021_real", "mos": mos}),
            "file_path": f"ml/datasets/new_dataset/{img_filename}",
            **feat_dict,
        }
    except Exception as exc:
        logger.warning(f"Failed to process {img_filename}: {exc}")
        return None


def process_dataset(
    dataset_dir: Path,
    output_manifest: Path,
    test_ratio: float = 0.20,
    seed: int = 42,
    num_workers: Optional[int] = None,
) -> pd.DataFrame:
    """
    Extracts features across all images in new_dataset and combines with synthetic benchmarks.
    """
    csv_path = dataset_dir / "BIQ2021.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"BIQ2021.csv not found in {dataset_dir}")

    df_meta = pd.read_csv(csv_path)
    logger.info(f"Loaded {len(df_meta)} records from {csv_path}")

    tasks = [
        (row["Images"], float(row["MOS"]), str(dataset_dir))
        for _, row in df_meta.iterrows()
    ]

    workers = num_workers or min(os.cpu_count() or 4, 16)
    logger.info(f"Starting parallel feature extraction on {len(tasks)} images with {workers} worker processes...")

    start_time = time.time()
    results = []

    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(extract_single_image, task) for task in tasks]
        total = len(futures)
        completed = 0

        for f in as_completed(futures):
            res = f.result()
            if res is not None:
                results.append(res)
            completed += 1
            if completed % 2000 == 0 or completed == total:
                elapsed = time.time() - start_time
                fps = completed / max(elapsed, 0.001)
                logger.info(f"Progress: {completed}/{total} images extracted ({fps:.1f} imgs/sec)")

    elapsed_total = time.time() - start_time
    logger.info(f"Extracted features for {len(results)} valid images in {elapsed_total:.2f}s!")

    df_real = pd.DataFrame(results)

    # Stratified Train/Test Split (80/20) by category
    rng = np.random.RandomState(seed)
    df_real["split"] = "train"

    test_indices = []
    for cat, group in df_real.groupby("category"):
        n_test = max(1, int(round(len(group) * test_ratio)))
        shuffled_idx = rng.permutation(group.index)
        test_indices.extend(shuffled_idx[:n_test])

    df_real.loc[test_indices, "split"] = "test"

    # Merge with synthetic controlled degradations for high optical sensitivity
    synth_path = _project_root / "ml" / "datasets" / "manifest_synthetic_backup.csv"
    if not synth_path.exists():
        synth_orig = _project_root / "ml" / "datasets" / "manifest.csv"
        if synth_orig.exists():
            df_old = pd.read_csv(synth_orig)
            if len(df_old) <= 500:
                df_old.to_csv(synth_path, index=False)

    if synth_path.exists():
        df_synth = pd.read_csv(synth_path)
        common_cols = [c for c in df_synth.columns if c in df_real.columns]
        df_combined = pd.concat([df_real[common_cols], df_synth[common_cols]], ignore_index=True)
        logger.info(f"Merged {len(df_real)} real-world samples + {len(df_synth)} synthetic samples -> {len(df_combined)} total samples")
    else:
        df_combined = df_real

    # Save manifest
    output_manifest.parent.mkdir(parents=True, exist_ok=True)
    df_combined.to_csv(output_manifest, index=False)
    logger.info(f"Saved dataset manifest to {output_manifest}")

    return df_combined


if __name__ == "__main__":
    new_dataset_dir = _project_root / "ml" / "datasets" / "new_dataset"
    out_manifest = _project_root / "ml" / "datasets" / "manifest.csv"
    process_dataset(new_dataset_dir, out_manifest)
