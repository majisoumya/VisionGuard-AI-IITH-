import csv
import json
import pytest
from pathlib import Path

from ml.training.generate_dataset import generate_dataset


def test_dataset_generation_pipeline(tmp_path):
    """Test generating a small reproducible dataset in temporary directory."""
    summary = generate_dataset(
        num_sources=10,
        test_ratio=0.30,
        seed=123,
        base_dir=tmp_path
    )

    assert summary["num_source_scenes"] == 10
    assert summary["test_source_scenes"] == 3
    assert summary["train_source_scenes"] == 7
    # 10 sources * (1 clean + 5 categories * 3 severities) = 10 * 16 = 160 samples
    assert summary["total_samples"] == 160
    assert summary["train_samples"] == 7 * 16
    assert summary["test_samples"] == 3 * 16

    # Verify manifest CSV exists and has headers
    csv_file = tmp_path / "manifest.csv"
    assert csv_file.exists()

    with open(csv_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 160
        first_row = rows[0]
        assert "sample_id" in first_row
        assert "source_id" in first_row
        assert "split" in first_row
        assert "category" in first_row
        assert "severity" in first_row
        assert "laplacian_variance" in first_row
        assert "noise_estimate" in first_row

    # Verify strict disjointness (anti-leakage)
    train_sources = {r["source_id"] for r in rows if r["split"] == "train"}
    test_sources = {r["source_id"] for r in rows if r["split"] == "test"}
    assert len(train_sources.intersection(test_sources)) == 0
    assert len(train_sources) == 7
    assert len(test_sources) == 3


def test_manifest_categories(tmp_path):
    """Verify all 6 quality categories are generated."""
    generate_dataset(num_sources=5, test_ratio=0.20, seed=99, base_dir=tmp_path)
    
    with open(tmp_path / "manifest.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        categories = {item["category"] for item in data}
        assert categories == {"clean", "blur", "underexposure", "overexposure", "noise", "severe_degradation"}
