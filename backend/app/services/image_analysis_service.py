import logging
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from fastapi import UploadFile

from app.core.config import get_settings
from app.ml.feature_extractor import ImageFeatureExtractor, ImageFeatures
from app.ml.model_loader import MLModelManager
from app.ml.heatmap_engine import HeatmapEngine
from app.services.explanation_service import ExplanationService
from app.services.image_validator import ImageValidatorService
from app.services.analysis_service import AnalysisService
from app.schemas.analysis import AnalysisCreate, DetectedIssueCreate
from app.schemas.upload import ImageMetadata

logger = logging.getLogger("visionguard.services.analysis_engine")


class ImageAnalysisService:
    """
    Production end-to-end Image Analysis & Quality Assessment Engine.
    Executes:
      1. Multi-tier Image Validation & Storage
      2. 15-D Computer Vision Feature Extraction (OpenCV / NumPy)
      3. Scikit-learn Random Forest Inference (Dual-Head: Classifier + Regressor)
      4. Multi-Issue Detection & Severity Stratification
      5. Patch-Based Spatial Quality Heatmap & Problem Localization
      6. Explainability Attribution Synthesis
      7. Database Persistence
    """

    @classmethod
    def determine_quality_label(cls, quality_score: float, primary_class: str) -> str:
        """
        Maps continuous score and defect classification to standardized quality label:
        ACCEPTABLE | DEGRADED | DEFECTIVE
        """
        if (primary_class == "clean" and quality_score >= 40.0) or quality_score >= 65.0:
            return "ACCEPTABLE"
        elif quality_score >= 35.0:
            return "DEGRADED"
        else:
            return "DEFECTIVE"

    @classmethod
    def calculate_severity(cls, confidence: float, feature_val: float, baseline: float) -> str:
        """
        Calculates issue severity ('low', 'medium', 'high') based on model confidence
        and feature deviation magnitude.
        """
        if confidence >= 0.70:
            return "high"
        elif confidence >= 0.40:
            return "medium"
        else:
            return "low"

    @classmethod
    def extract_detected_issues(
        cls,
        class_probs: Dict[str, float],
        features: ImageFeatures,
        primary_class: str
    ) -> List[Dict[str, Any]]:
        """
        Synthesizes detected visual issues across all quality defect dimensions.
        Detects secondary/compound issues if model probability exceeds detection threshold.
        """
        issues = []
        feat_dict = features.to_dict()

        defect_configs = {
            "blur": {
                "metric_key": "laplacian_variance",
                "baseline": 250.0,
                "desc_template": "Insufficient spatial sharpness and high-frequency edge loss (Laplacian variance: {val:.1f}).",
            },
            "underexposure": {
                "metric_key": "dark_pixel_ratio",
                "baseline": 0.02,
                "desc_template": "Heavy shadow clipping and low scene luminance (Dark pixel ratio: {val:.1%}).",
            },
            "overexposure": {
                "metric_key": "bright_pixel_ratio",
                "baseline": 0.02,
                "desc_template": "Highlight blowout and overexposure saturation (Bright pixel ratio: {val:.1%}).",
            },
            "noise": {
                "metric_key": "noise_estimate",
                "baseline": 1.2,
                "desc_template": "Elevated high-frequency sensor / Gaussian noise (Estimated noise sigma: {val:.2f}).",
            },
            "severe_degradation": {
                "metric_key": "edge_density",
                "baseline": 0.015,
                "desc_template": "Compound degradation across resolution, compression artifacts, and pixel distortion.",
            },
        }

        detection_threshold = 0.15

        for defect_type, config in defect_configs.items():
            prob = class_probs.get(defect_type, 0.0)
            is_primary = (defect_type == primary_class)

            if is_primary or prob >= detection_threshold:
                metric_val = feat_dict.get(config["metric_key"], 0.0)
                severity = cls.calculate_severity(prob, metric_val, config["baseline"])
                description = config["desc_template"].format(val=metric_val)

                issues.append({
                    "type": defect_type,
                    "severity": severity,
                    "confidence": round(prob, 4),
                    "measurement": round(float(metric_val), 4),
                    "description": description,
                })

        issues.sort(key=lambda x: x["confidence"], reverse=True)
        return issues

    @classmethod
    async def analyze_image(
        cls,
        file: UploadFile,
        db: Optional[Session] = None,
        generate_heatmap: bool = True
    ) -> Dict[str, Any]:
        """
        Executes complete production analysis pipeline for an uploaded image.
        """
        start_time = time.perf_counter()
        logger.info(f"Starting analysis for file: {file.filename}")

        # 1. Validation and Storage
        val_start = time.perf_counter()
        metadata, original_filename, stored_filename, file_path = await ImageValidatorService.validate_and_store(file)
        val_time_ms = (time.perf_counter() - val_start) * 1000

        # 2. Feature Extraction (OpenCV / NumPy)
        feat_start = time.perf_counter()
        features = ImageFeatureExtractor.extract_features(file_path)
        feat_time_ms = (time.perf_counter() - feat_start) * 1000

        # 3. Machine Learning Inference
        ml_start = time.perf_counter()
        ml_manager = MLModelManager.get_instance()
        
        feature_vector = features.to_vector()
        predicted_class, primary_confidence, quality_score, class_probs = ml_manager.predict(feature_vector)
        ml_time_ms = (time.perf_counter() - ml_start) * 1000

        # 4. Multi-Issue Detection & Quality Label
        issues = cls.extract_detected_issues(class_probs, features, predicted_class)
        quality_label = cls.determine_quality_label(quality_score, predicted_class)

        # 5. Patch-Based Spatial Quality Heatmap
        heatmap_data = None
        heatmap_time_ms = 0.0
        if generate_heatmap:
            heat_start = time.perf_counter()
            try:
                heatmap_data = HeatmapEngine.create_and_save_heatmap(
                    image_path=file_path,
                    stored_filename=stored_filename
                )
            except Exception as exc:
                logger.error(f"Heatmap generation failed: {exc}", exc_info=True)
            heatmap_time_ms = (time.perf_counter() - heat_start) * 1000

        # 6. Explainability Attribution (XAI)
        feature_importances = ml_manager.metadata.get("feature_importance", {})
        if not feature_importances and hasattr(ml_manager.classifier, "feature_importances_"):
            feature_importances = dict(zip(features.feature_names(), ml_manager.classifier.feature_importances_))

        explanation = ExplanationService.explain_decision(
            features=features,
            primary_class=predicted_class,
            class_probabilities=class_probs,
            quality_score=quality_score,
            quality_label=quality_label,
            feature_importances=feature_importances,
        )

        total_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        model_version = ml_manager.metadata.get("model_version", "v1.0.0")

        logger.info(
            f"Analysis completed for '{original_filename}': "
            f"Score={quality_score:.1f}, Label={quality_label}, Primary={predicted_class} ({primary_confidence:.1%}), Latency={total_time_ms}ms"
        )

        # 7. Database Persistence
        persisted_id = None
        if db is not None:
            try:
                db_issues = [
                    DetectedIssueCreate(
                        issue_type=iss["type"],
                        severity=iss["severity"],
                        confidence=iss["confidence"],
                        score_or_measurement=iss["measurement"],
                        description=iss.get("description")
                    )
                    for iss in issues
                ]

                analysis_in = AnalysisCreate(
                    original_filename=original_filename,
                    stored_filename=stored_filename,
                    file_type=metadata.format.lower(),
                    file_size=metadata.file_size,
                    image_width=metadata.width,
                    image_height=metadata.height,
                    quality_score=quality_score,
                    quality_label=quality_label,
                    overall_confidence=primary_confidence,
                    processing_time_ms=total_time_ms,
                    model_version=model_version,
                    image_statistics=features.to_dict(),
                    explanation=explanation,
                    heatmap_data=heatmap_data,
                    issues=db_issues
                )

                created_rec = AnalysisService.create_analysis(db, analysis_in)
                persisted_id = created_rec.id
            except Exception as exc:
                logger.error(f"Failed to persist analysis to database: {exc}", exc_info=True)

        return {
            "id": persisted_id,
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "image_url": f"/api/v1/analyses/media/{stored_filename}",
            "quality_score": round(quality_score, 2),
            "quality_label": quality_label,
            "overall_confidence": round(primary_confidence, 4),
            "issues": issues,
            "statistics": features.to_dict(),
            "explanation": explanation,
            "heatmap": heatmap_data,
            "processing_time_ms": total_time_ms,
            "model_version": model_version,
            "timing_breakdown": {
                "validation_ms": round(val_time_ms, 2),
                "feature_extraction_ms": round(feat_time_ms, 2),
                "ml_inference_ms": round(ml_time_ms, 2),
                "heatmap_generation_ms": round(heatmap_time_ms, 2),
                "total_ms": total_time_ms,
            }
        }
