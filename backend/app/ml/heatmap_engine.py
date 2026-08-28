import logging
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import cv2
import numpy as np

from app.core.config import get_settings
from app.ml.feature_extractor import ImageFeatureExtractor
from app.ml.model_loader import MLModelManager

logger = logging.getLogger("visionguard.ml.heatmap")


class HeatmapEngine:
    """
    Local patch-based image quality analysis and spatial degradation localization engine.
    Optimized with vectorized batch ML prediction and bicubic spatial interpolation.
    """

    @classmethod
    def analyze_spatial_quality(
        cls,
        image: np.ndarray,
        grid_divisions: int = 5,
        min_patch_size: int = 32
    ) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """
        Divides the image into a spatial grid of patches, extracts features,
        and performs vectorized batch ML inference for maximum throughput.
        """
        h, w = image.shape[:2]
        
        # Handle small images safely
        if h < min_patch_size * 2 or w < min_patch_size * 2:
            num_y = max(1, h // min_patch_size)
            num_x = max(1, w // min_patch_size)
        else:
            num_y = max(2, min(grid_divisions, h // min_patch_size))
            num_x = max(2, min(grid_divisions, w // min_patch_size))

        patch_h = max(16, h // num_y)
        patch_w = max(16, w // num_x)

        y_starts = [int(i * (h - patch_h) / max(1, num_y - 1)) for i in range(num_y)] if num_y > 1 else [0]
        x_starts = [int(i * (w - patch_w) / max(1, num_x - 1)) for i in range(num_x)] if num_x > 1 else [0]

        ny = len(y_starts)
        nx = len(x_starts)
        quality_grid = np.zeros((ny, nx), dtype=np.float32)
        patch_records = []
        feature_vectors = []

        # 1. Feature extraction loop across grid
        for yi, y in enumerate(y_starts):
            for xi, x in enumerate(x_starts):
                actual_h = min(patch_h, h - y)
                actual_w = min(patch_w, w - x)
                patch = image[y:y+actual_h, x:x+actual_w]

                try:
                    features = ImageFeatureExtractor.extract_features(patch)
                    vec = features.to_vector()
                except Exception as exc:
                    logger.debug(f"Patch extraction error at ({x}, {y}): {exc}")
                    vec = np.zeros(15, dtype=np.float32)

                feature_vectors.append(vec)
                patch_records.append({
                    "grid_pos": (yi, xi),
                    "x": int(x),
                    "y": int(y),
                    "width": int(actual_w),
                    "height": int(actual_h),
                })

        # 2. Vectorized batch ML inference (1 single scikit-learn forward pass)
        ml_manager = MLModelManager.get_instance()
        if feature_vectors and ml_manager.is_loaded and ml_manager.classifier and ml_manager.regressor:
            X_batch = np.vstack(feature_vectors)
            pred_classes = ml_manager.classifier.predict(X_batch)
            probabilities = ml_manager.classifier.predict_proba(X_batch)
            scores = np.clip(ml_manager.regressor.predict(X_batch), 0.0, 100.0)
            classes = ml_manager.classifier.classes_

            patch_details = []
            for idx, rec in enumerate(patch_records):
                yi, xi = rec["grid_pos"]
                score = float(scores[idx])
                pred_cls = str(pred_classes[idx])
                cls_idx = list(classes).index(pred_cls) if pred_cls in classes else 0
                conf = float(probabilities[idx][cls_idx])

                quality_grid[yi, xi] = score
                patch_details.append({
                    "x": rec["x"],
                    "y": rec["y"],
                    "width": rec["width"],
                    "height": rec["height"],
                    "quality_score": round(score, 2),
                    "primary_defect": pred_cls,
                    "confidence": round(conf, 4),
                })
        else:
            # Fallback
            quality_grid.fill(70.0)
            patch_details = [
                {
                    "x": r["x"],
                    "y": r["y"],
                    "width": r["width"],
                    "height": r["height"],
                    "quality_score": 70.0,
                    "primary_defect": "clean",
                    "confidence": 0.8,
                }
                for r in patch_records
            ]

        return quality_grid, patch_details

    @classmethod
    def generate_heatmap_overlay(
        cls,
        image: np.ndarray,
        quality_grid: np.ndarray,
        alpha: float = 0.45
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Upscales the low-resolution quality grid to match full image dimensions,
        applies a perceptually intuitive colormap (Red = Low Quality, Blue/Green = High Quality),
        and blends it onto the original image.
        """
        h, w = image.shape[:2]

        resized_quality = cv2.resize(quality_grid, (w, h), interpolation=cv2.INTER_CUBIC)
        resized_quality = np.clip(resized_quality, 0.0, 100.0)

        # Invert so 0 quality (bad) -> 255 (Red in JET), 100 quality (good) -> 0 (Blue/Green in JET)
        defect_intensity = ((100.0 - resized_quality) * 2.55).astype(np.uint8)
        colored_heatmap = cv2.applyColorMap(defect_intensity, cv2.COLORMAP_JET)

        if image.ndim == 2:
            base_bgr = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            base_bgr = image

        overlay_image = cv2.addWeighted(base_bgr, 1.0 - alpha, colored_heatmap, alpha, 0)
        return overlay_image, colored_heatmap

    @classmethod
    def identify_worst_regions(
        cls,
        patch_details: List[Dict[str, Any]],
        top_k: int = 4,
        quality_threshold: float = 65.0
    ) -> List[Dict[str, Any]]:
        """
        Extracts the lowest quality localized regions below quality_threshold.
        """
        defective_patches = [p for p in patch_details if p["quality_score"] < quality_threshold or p["primary_defect"] != "clean"]
        defective_patches.sort(key=lambda p: p["quality_score"])

        worst_regions = []
        for idx, patch in enumerate(defective_patches[:top_k]):
            score = patch["quality_score"]
            if score < 35.0:
                severity = "high"
            elif score < 55.0:
                severity = "medium"
            else:
                severity = "low"

            worst_regions.append({
                "region_id": idx + 1,
                "box_x": patch["x"],
                "box_y": patch["y"],
                "width": patch["width"],
                "height": patch["height"],
                "quality_score": patch["quality_score"],
                "primary_defect": patch["primary_defect"],
                "confidence": patch["confidence"],
                "severity": severity,
            })

        return worst_regions

    @classmethod
    def create_and_save_heatmap(
        cls,
        image_path: Path,
        stored_filename: str
    ) -> Dict[str, Any]:
        """
        Full pipeline: loads image, runs spatial analysis, generates heatmap overlay,
        persists overlay image to disk, and returns metadata.
        """
        img = ImageFeatureExtractor.load_image(image_path)
        quality_grid, patch_details = cls.analyze_spatial_quality(img)
        overlay_img, _ = cls.generate_heatmap_overlay(img, quality_grid)

        # Draw bounding boxes on worst regions
        worst_regions = cls.identify_worst_regions(patch_details, top_k=3)
        for r in worst_regions:
            x, y, rw, rh = r["box_x"], r["box_y"], r["width"], r["height"]
            cv2.rectangle(overlay_img, (x, y), (x + rw, y + rh), (0, 0, 255), 2)
            label_text = f"#{r['region_id']} {r['primary_defect']} ({r['quality_score']:.0f})"
            cv2.putText(overlay_img, label_text, (x + 4, max(18, y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)

        upload_dir = (image_path.parent).resolve()
        heatmap_filename = f"heatmap_{stored_filename}"
        heatmap_path = upload_dir / heatmap_filename

        cv2.imwrite(str(heatmap_path), overlay_img)
        logger.info(f"Generated spatial quality heatmap: {heatmap_filename}")

        min_score = float(np.min(quality_grid))
        max_score = float(np.max(quality_grid))
        avg_score = float(np.mean(quality_grid))

        return {
            "heatmap_filename": heatmap_filename,
            "heatmap_url": f"/api/v1/analyses/media/{heatmap_filename}",
            "grid_size": f"{quality_grid.shape[1]}x{quality_grid.shape[0]}",
            "min_local_score": round(min_score, 2),
            "max_local_score": round(max_score, 2),
            "average_local_score": round(avg_score, 2),
            "worst_regions": worst_regions,
            "localization_type": "Patch-based quality localization (evaluating local sharpness, exposure, and noise gradients)",
        }
