import logging
from typing import Dict, List, Any, Optional
import numpy as np

from app.ml.feature_extractor import ImageFeatures

logger = logging.getLogger("visionguard.services.explanation")

# Nominal baseline reference statistics for clean, high-quality images
NOMINAL_BASELINES: Dict[str, Dict[str, Any]] = {
    "laplacian_variance": {
        "meaning": "sharpness",
        "user_label": "Spatial Edge Sharpness & Focus",
        "nominal": 250.0,
        "direction_meaning": {"suppressed": "Blurry / loss of focus", "elevated": "Ultra-sharp / high-frequency edges"},
        "unit": "variance"
    },
    "tenengrad_gradient": {
        "meaning": "gradient_sharpness",
        "user_label": "Fine Detail & Micro-Edge Energy",
        "nominal": 1500.0,
        "direction_meaning": {"suppressed": "Defocus / smeared edges", "elevated": "Crisp micro-textures"},
        "unit": "gradient energy"
    },
    "noise_estimate": {
        "meaning": "sensor_noise",
        "user_label": "High-Frequency Noise & Sensor Grain",
        "nominal": 1.2,
        "direction_meaning": {"suppressed": "Clean / smooth", "elevated": "Excessive sensor grain / noise"},
        "unit": "sigma"
    },
    "dark_pixel_ratio": {
        "meaning": "shadow_clipping",
        "user_label": "Deep Shadow & Underexposure Ratio",
        "nominal": 0.02,
        "direction_meaning": {"suppressed": "Well-exposed shadows", "elevated": "Severely underexposed / clipped blacks"},
        "unit": "%"
    },
    "bright_pixel_ratio": {
        "meaning": "highlight_blowout",
        "user_label": "Blown Highlight & Overexposure Ratio",
        "nominal": 0.02,
        "direction_meaning": {"suppressed": "Controlled highlights", "elevated": "Blown highlights / clipped whites"},
        "unit": "%"
    },
    "mean_brightness": {
        "meaning": "average_luminance",
        "user_label": "Overall Scene Illumination",
        "nominal": 128.0,
        "direction_meaning": {"suppressed": "Dark / poorly lit", "elevated": "Very bright scene"},
        "unit": "intensity (0-255)"
    },
    "dynamic_range": {
        "meaning": "tonal_range",
        "user_label": "Usable Dynamic Tonal Range",
        "nominal": 140.0,
        "direction_meaning": {"suppressed": "Compressed / narrow tonal range", "elevated": "Full tonal depth"},
        "unit": "grayscale span"
    },
    "michelson_contrast": {
        "meaning": "contrast",
        "user_label": "Luminance Dynamic Modulation",
        "nominal": 0.50,
        "direction_meaning": {"suppressed": "Faded / low contrast", "elevated": "High dynamic contrast"},
        "unit": "ratio (0-1)"
    },
    "contrast_rms": {
        "meaning": "contrast_spread",
        "user_label": "RMS Luminance Standard Deviation",
        "nominal": 40.0,
        "direction_meaning": {"suppressed": "Flat / low contrast", "elevated": "Rich tonal contrast"},
        "unit": "std"
    },
    "edge_density": {
        "meaning": "texture_structure",
        "user_label": "Structural Detail & Contour Density",
        "nominal": 0.015,
        "direction_meaning": {"suppressed": "Featureless / heavy compression", "elevated": "Dense geometric contours"},
        "unit": "density"
    },
    "entropy": {
        "meaning": "information_content",
        "user_label": "Shannon Information Entropy",
        "nominal": 6.5,
        "direction_meaning": {"suppressed": "Information loss / posterization", "elevated": "Rich information content"},
        "unit": "bits"
    },
    "colorfulness": {
        "meaning": "color_intensity",
        "user_label": "Chromatic Vividness (Hasler-Süsstrunk)",
        "nominal": 60.0,
        "direction_meaning": {"suppressed": "Muted / monochromatic", "elevated": "Vibrant colors"},
        "unit": "metric"
    },
    "mean_saturation": {
        "meaning": "saturation",
        "user_label": "Average Color Saturation",
        "nominal": 0.50,
        "direction_meaning": {"suppressed": "Desaturated / washed out", "elevated": "Deeply saturated"},
        "unit": "ratio (0-1)"
    },
    "saturation_std": {
        "meaning": "color_spread",
        "user_label": "Color Saturation Variance",
        "nominal": 0.15,
        "direction_meaning": {"suppressed": "Uniform palette", "elevated": "Diverse color palette"},
        "unit": "std"
    },
    "brightness_std": {
        "meaning": "luminance_spread",
        "user_label": "Luminance Variation",
        "nominal": 40.0,
        "direction_meaning": {"suppressed": "Uniform lighting", "elevated": "High light/shadow variance"},
        "unit": "std"
    },
}


class ExplanationService:
    """
    Explainable AI (XAI) Service providing deterministic, mathematically grounded,
    and user-friendly explanations of image quality assessments.
    """

    @classmethod
    def explain_decision(
        cls,
        features: ImageFeatures,
        primary_class: str,
        class_probabilities: Dict[str, float],
        quality_score: float,
        quality_label: str,
        feature_importances: Dict[str, float],
    ) -> Dict[str, Any]:
        """
        Produces an explainability report linking physical CV measurements,
        model Gini importances, and posterior classification probabilities.
        """
        feat_dict = features.to_dict()
        contributions = []

        for feat_name, value in feat_dict.items():
            meta = NOMINAL_BASELINES.get(feat_name, {
                "meaning": feat_name,
                "user_label": feat_name.replace("_", " ").title(),
                "nominal": 1.0,
                "direction_meaning": {"suppressed": "Below nominal", "elevated": "Above nominal"},
                "unit": "value"
            })

            nominal = meta["nominal"]
            importance = feature_importances.get(feat_name, 0.05)

            # Compute relative signed deviation
            if nominal != 0:
                rel_deviation = (value - nominal) / nominal
            else:
                rel_deviation = value - nominal

            direction = "nominal"
            if rel_deviation > 0.15:
                direction = "elevated"
            elif rel_deviation < -0.15:
                direction = "suppressed"

            # Weighted impact score based on Random Forest feature importance
            impact_score = round(abs(rel_deviation) * importance * 100, 3)

            # User friendly explanation
            explanation_note = cls._generate_feature_explanation(
                feat_name=feat_name,
                meta=meta,
                value=value,
                nominal=nominal,
                direction=direction,
                importance=importance
            )

            contributions.append({
                "feature": feat_name,
                "meaning": meta["meaning"],
                "user_label": meta["user_label"],
                "measured_value": round(float(value), 4),
                "reference_nominal_value": float(nominal),
                "unit": meta["unit"],
                "importance": round(float(importance), 4),
                "impact_score": impact_score,
                "direction": direction,
                "user_friendly_explanation": explanation_note,
            })

        # Sort factors by impact score descending
        contributions.sort(key=lambda c: c["impact_score"], reverse=True)
        top_factors = contributions[:5]

        # Generate holistic summary
        confidence = float(class_probabilities.get(primary_class, 1.0))
        summary = cls._generate_summary(
            primary_class=primary_class,
            quality_score=quality_score,
            quality_label=quality_label,
            confidence=confidence,
            top_factors=top_factors
        )

        return {
            "top_contributing_factors": top_factors,
            "all_evaluated_factors": contributions,
            "summary": summary,
            "model_decision": {
                "primary_defect_class": primary_class,
                "classification_confidence": round(confidence, 4),
                "predicted_quality_score": round(quality_score, 2),
                "assigned_quality_label": quality_label,
                "class_probabilities": class_probabilities,
            },
            "technical_statistics": feat_dict,
        }

    @classmethod
    def _generate_feature_explanation(
        cls,
        feat_name: str,
        meta: Dict[str, Any],
        value: float,
        nominal: float,
        direction: str,
        importance: float
    ) -> str:
        label = meta["user_label"]
        dir_meaning = meta["direction_meaning"].get(direction, "Within nominal bounds")
        
        if direction == "nominal":
            return f"{label} is within nominal bounds (measured: {value:.2f}, baseline: {nominal:.2f})."
        elif direction == "suppressed":
            return (
                f"{label} is significantly lower than nominal baseline ({value:.2f} vs {nominal:.2f}), "
                f"indicating {dir_meaning.lower()} (model weight: {importance:.1%})."
            )
        else:
            return (
                f"{label} is significantly higher than nominal baseline ({value:.2f} vs {nominal:.2f}), "
                f"indicating {dir_meaning.lower()} (model weight: {importance:.1%})."
            )

    @classmethod
    def _generate_summary(
        cls,
        primary_class: str,
        quality_score: float,
        quality_label: str,
        confidence: float,
        top_factors: List[Dict[str, Any]]
    ) -> str:
        conf_pct = confidence * 100.0

        if primary_class == "clean":
            return (
                f"The image is evaluated as {quality_label} with an overall quality score of {quality_score:.1f}/100 "
                f"and {conf_pct:.1f}% model confidence. All primary optical indicators (sharpness, noise, and exposure balance) "
                f"satisfy reference thresholds without significant defect signatures."
            )

        top_names = [f"{f['user_label']} ({f['direction']}, measured: {f['measured_value']})" for f in top_factors[:2]]
        factors_str = " and ".join(top_names)

        defect_descriptions = {
            "blur": "optical defocus and high-frequency edge attenuation",
            "underexposure": "insufficient scene luminance and severe shadow clipping",
            "overexposure": "excessive illumination and blown-out highlight clipping",
            "noise": "elevated high-frequency sensor grain and pixel variance",
            "severe_degradation": "multiple compound corruptions and structural distortion",
        }

        specific_reason = defect_descriptions.get(primary_class, "visual degradation")

        return (
            f"The image is classified as {primary_class.upper()} with {conf_pct:.1f}% confidence, "
            f"resulting in a {quality_label} rating (Quality Score: {quality_score:.1f}/100). "
            f"The assessment was primarily driven by {factors_str}, which directly caused {specific_reason}."
        )
