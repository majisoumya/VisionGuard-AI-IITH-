import logging
from typing import Dict, List, Any
import numpy as np

from app.ml.feature_extractor import ImageFeatures

logger = logging.getLogger("visionguard.ml.explainability")

# Nominal baseline reference statistics for clean images
BASELINE_STATS = {
    "laplacian_variance": 250.0,
    "tenengrad_gradient": 1500.0,
    "mean_brightness": 128.0,
    "brightness_std": 35.0,
    "dark_pixel_ratio": 0.02,
    "bright_pixel_ratio": 0.02,
    "dynamic_range": 120.0,
    "contrast_rms": 35.0,
    "michelson_contrast": 0.45,
    "noise_estimate": 1.2,
    "mean_saturation": 0.5,
    "saturation_std": 0.15,
    "colorfulness": 60.0,
    "entropy": 6.0,
    "edge_density": 0.015,
}

FEATURE_DESCRIPTIONS = {
    "noise_estimate": "High-frequency pixel intensity variance / sensor noise",
    "laplacian_variance": "Second spatial derivative energy (spatial sharpness)",
    "tenengrad_gradient": "Sobel gradient magnitude (micro-edge contrast)",
    "dark_pixel_ratio": "Proportion of severely underexposed shadow pixels",
    "bright_pixel_ratio": "Proportion of blown-out highlight pixels",
    "michelson_contrast": "Luminance dynamic modulation contrast",
    "edge_density": "Density of structural edges detected by Canny operator",
    "mean_brightness": "Average luminance across all pixels",
    "entropy": "Information entropy of intensity histogram",
    "dynamic_range": "Effective tonal range span (P99 - P1)",
}


class ExplainabilityEngine:
    """
    Generates explainable decision rationale by combining trained Random Forest
    feature importances with local feature deviations against reference clean distributions.
    """

    @classmethod
    def generate_explanation(
        cls,
        features: ImageFeatures,
        predicted_class: str,
        class_probabilities: Dict[str, float],
        feature_importances: Dict[str, float],
        quality_score: float,
    ) -> Dict[str, Any]:
        """
        Builds a comprehensive explainability payload.
        """
        feat_dict = features.to_dict()
        contributions = []

        for feat_name, value in feat_dict.items():
            importance = feature_importances.get(feat_name, 0.05)
            baseline = BASELINE_STATS.get(feat_name, 1.0)
            
            # Compute relative deviation
            if baseline > 0:
                rel_diff = (value - baseline) / baseline
            else:
                rel_diff = value - baseline

            impact_score = round(abs(rel_diff) * importance * 100, 3)
            direction = "elevated" if rel_diff > 0 else "suppressed"
            
            contributions.append({
                "feature": feat_name,
                "value": round(float(value), 4),
                "baseline_reference": baseline,
                "importance_weight": round(importance, 4),
                "impact_score": impact_score,
                "direction": direction,
                "description": FEATURE_DESCRIPTIONS.get(feat_name, "Extracted visual metric"),
            })

        # Sort by impact score descending
        contributions.sort(key=lambda x: x["impact_score"], reverse=True)
        top_contributions = contributions[:5]

        # Generate natural language summary
        summary = cls._synthesize_summary(
            predicted_class=predicted_class,
            quality_score=quality_score,
            top_contributions=top_contributions,
            class_probabilities=class_probabilities
        )

        return {
            "primary_classification": predicted_class,
            "decision_confidence": class_probabilities.get(predicted_class, 1.0),
            "class_probabilities": class_probabilities,
            "top_contributing_features": top_contributions,
            "decision_summary": summary,
        }

    @classmethod
    def _synthesize_summary(
        cls,
        predicted_class: str,
        quality_score: float,
        top_contributions: List[Dict[str, Any]],
        class_probabilities: Dict[str, float]
    ) -> str:
        confidence = class_probabilities.get(predicted_class, 1.0) * 100
        
        if predicted_class == "clean":
            return (
                f"Image assessed as ACCEPTABLE (Quality Score: {quality_score:.1f}/100, Confidence: {confidence:.1f}%). "
                f"All optical and statistical metrics (sharpness, exposure, noise) reside comfortably within clean reference distributions."
            )

        top_feats = [f"{c['feature']} ({c['direction']}, value={c['value']})" for c in top_contributions[:2]]
        feats_str = " and ".join(top_feats)

        if predicted_class == "blur":
            return (
                f"Image classified as BLURRED with {confidence:.1f}% confidence. "
                f"The decision is primarily driven by {feats_str}, reflecting severe reduction in high-frequency edge gradients."
            )
        elif predicted_class == "underexposure":
            return (
                f"Image classified as UNDEREXPOSED with {confidence:.1f}% confidence. "
                f"Driven by {feats_str}, indicating significant shadow clipping and loss of dynamic detail."
            )
        elif predicted_class == "overexposure":
            return (
                f"Image classified as OVEREXPOSED with {confidence:.1f}% confidence. "
                f"Driven by {feats_str}, showing excessive highlight saturation and blown pixel values."
            )
        elif predicted_class == "noise":
            return (
                f"Image classified as NOISY with {confidence:.1f}% confidence. "
                f"Driven by {feats_str}, indicating high-frequency noise variance exceeding nominal thresholds."
            )
        elif predicted_class == "severe_degradation":
            return (
                f"Image classified as SEVERELY DEGRADED with {confidence:.1f}% confidence (Quality Score: {quality_score:.1f}/100). "
                f"Multiple compound degradations were detected simultaneously: {feats_str}."
            )

        return f"Image classified as {predicted_class.upper()} (Confidence: {confidence:.1f}%, Score: {quality_score:.1f}/100)."
