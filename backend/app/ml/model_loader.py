import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import joblib
import numpy as np

logger = logging.getLogger("visionguard.ml.loader")

_project_root = Path(__file__).resolve().parent.parent.parent.parent


class MLModelManager:
    """
    Thread-safe manager that loads, caches, and provides inference methods
    for the locally trained VisionGuard AI models.
    """
    _instance: Optional["MLModelManager"] = None

    def __init__(self, models_dir: Optional[Path] = None):
        if models_dir is None:
            # Check ml/models relative to project root
            models_dir = (_project_root / "ml" / "models").resolve()

        self.models_dir = models_dir
        self.classifier = None
        self.regressor = None
        self.feature_names: List[str] = []
        self.metadata: Dict[str, Any] = {}
        self.is_loaded = False
        self.load_models()

    @classmethod
    def get_instance(cls, models_dir: Optional[Path] = None) -> "MLModelManager":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = MLModelManager(models_dir)
        return cls._instance

    def load_models(self) -> None:
        """Loads serialized scikit-learn models and metadata from disk."""
        clf_path = self.models_dir / "quality_classifier.joblib"
        reg_path = self.models_dir / "quality_regressor.joblib"
        feat_path = self.models_dir / "feature_names.json"
        meta_path = self.models_dir / "model_metadata.json"

        if not clf_path.exists() or not reg_path.exists():
            logger.warning(f"Model artifacts not found in {self.models_dir}. AI inference will operate in uncalibrated fallback mode.")
            self.is_loaded = False
            return

        try:
            self.classifier = joblib.load(clf_path)
            self.regressor = joblib.load(reg_path)
            
            with open(feat_path, "r", encoding="utf-8") as f:
                self.feature_names = json.load(f)

            if meta_path.exists():
                with open(meta_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)

            self.is_loaded = True
            logger.info(f"Loaded ML Models v{self.metadata.get('model_version', 'v1.0.0')} from {self.models_dir}")
        except Exception as exc:
            logger.error(f"Failed to load ML model artifacts: {exc}", exc_info=True)
            self.is_loaded = False

    def predict(self, feature_vector: np.ndarray) -> Tuple[str, float, float, Dict[str, float]]:
        """
        Executes local AI model inference.
        Returns:
            primary_class: str
            primary_confidence: float (0.0 to 1.0)
            quality_score: float (0.0 to 100.0)
            class_probabilities: Dict[str, float]
        """
        if not self.is_loaded or self.classifier is None or self.regressor is None:
            raise RuntimeError("ML Models are not loaded. Please ensure models are trained and present in ml/models.")

        vec = feature_vector.reshape(1, -1)

        # Class prediction and probability distribution
        predicted_class = str(self.classifier.predict(vec)[0])
        probabilities = self.classifier.predict_proba(vec)[0]
        classes = self.classifier.classes_

        class_probs = {
            str(cls_name): round(float(prob), 4)
            for cls_name, prob in zip(classes, probabilities)
        }
        primary_confidence = float(class_probs.get(predicted_class, 0.0))

        # Continuous quality score prediction from Regressor
        raw_score = float(self.regressor.predict(vec)[0])
        quality_score = float(np.clip(raw_score, 0.0, 100.0))

        return predicted_class, primary_confidence, quality_score, class_probs
