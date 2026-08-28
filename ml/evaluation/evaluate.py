import argparse
import json
import logging
import sys
from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score

_project_root = Path(__file__).resolve().parent.parent.parent
for p in [_project_root, _project_root / "backend"]:
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from app.ml.feature_extractor import ImageFeatures

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("model_evaluator")


def evaluate_model(models_dir: Path, manifest_path: Path, split: str = "test"):
    clf_path = models_dir / "quality_classifier.joblib"
    reg_path = models_dir / "quality_regressor.joblib"
    features_path = models_dir / "feature_names.json"

    if not clf_path.exists() or not reg_path.exists():
        raise FileNotFoundError(f"Model artifacts missing from {models_dir}")

    clf = joblib.load(clf_path)
    reg = joblib.load(reg_path)
    with open(features_path, "r", encoding="utf-8") as f:
        feature_cols = json.load(f)

    df = pd.read_csv(manifest_path)
    if split in ("train", "test"):
        eval_df = df[df["split"] == split].copy()
    else:
        eval_df = df.copy()

    logger.info(f"Evaluating {len(eval_df)} samples on '{split}' partition...")

    X = eval_df[feature_cols].values
    y_true = eval_df["category"].values

    y_pred = clf.predict(X)
    acc = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, average="macro")
    
    print("\n" + "="*50)
    print(f"EVALUATION SUMMARY ({split.upper()} SET)")
    print("="*50)
    print(f"Total Evaluated Samples: {len(eval_df)}")
    print(f"Accuracy               : {acc * 100:.2f}%")
    print(f"Macro F1-Score         : {f1 * 100:.2f}%\n")
    print("Classification Report:")
    print(classification_report(y_true, y_pred, target_names=clf.classes_))
    print("\nConfusion Matrix:")
    print(pd.DataFrame(confusion_matrix(y_true, y_pred, labels=clf.classes_),
                       index=clf.classes_, columns=clf.classes_).to_string())


def main():
    parser = argparse.ArgumentParser(description="VisionGuard AI Model Evaluation CLI")
    parser.add_argument("--models-dir", type=str, default="ml/models")
    parser.add_argument("--manifest", type=str, default="ml/datasets/manifest.csv")
    parser.add_argument("--split", type=str, default="test", choices=["train", "test", "all"])
    args = parser.parse_args()

    evaluate_model(
        models_dir=(_project_root / args.models_dir).resolve(),
        manifest_path=(_project_root / args.manifest).resolve(),
        split=args.split
    )


if __name__ == "__main__":
    main()
