import numpy as np
import pytest
from app.ml.feature_extractor import ImageFeatureExtractor


def test_cv_grayscale_2d_input():
    """Verify single-channel 2D grayscale matrices extract without error and record zero saturation."""
    extractor = ImageFeatureExtractor()
    gray_image = np.random.randint(50, 200, size=(100, 100), dtype=np.uint8)

    features = extractor.extract_features(gray_image)

    assert features.mean_saturation == 0.0
    assert features.saturation_std == 0.0
    assert features.colorfulness == 0.0
    assert features.laplacian_variance >= 0.0
    assert not np.isnan(features.contrast_rms)
    assert not np.isinf(features.contrast_rms)


def test_cv_very_small_images():
    """Verify that very small images (16x16, 8x8, 4x4) are processed safely without index out of bound errors."""
    extractor = ImageFeatureExtractor()

    for size in [(16, 16), (8, 8), (4, 4)]:
        small_img = np.random.randint(0, 255, size=(size[0], size[1], 3), dtype=np.uint8)
        features = extractor.extract_features(small_img)

        vec = features.to_vector()
        assert len(vec) == 15
        assert not any(np.isnan(v) for v in vec)
        assert not any(np.isinf(v) for v in vec)


def test_cv_uniform_solid_black_image():
    """Verify solid black image (all zeros) has zero contrast and zero sharpness without division by zero."""
    extractor = ImageFeatureExtractor()
    black_img = np.zeros((128, 128, 3), dtype=np.uint8)

    features = extractor.extract_features(black_img)

    assert features.mean_brightness == 0.0
    assert features.contrast_rms == 0.0
    assert features.dark_pixel_ratio == 1.0
    assert features.bright_pixel_ratio == 0.0
    assert features.laplacian_variance == 0.0
    assert not np.isnan(features.michelson_contrast)


def test_cv_uniform_solid_white_image():
    """Verify solid white image (all 255s) has 100% bright pixels and zero sharpness."""
    extractor = ImageFeatureExtractor()
    white_img = np.full((128, 128, 3), 255, dtype=np.uint8)

    features = extractor.extract_features(white_img)

    assert features.mean_brightness == 255.0
    assert features.contrast_rms == 0.0
    assert features.bright_pixel_ratio == 1.0
    assert features.dark_pixel_ratio == 0.0
    assert features.laplacian_variance == 0.0
    assert not np.isnan(features.michelson_contrast)


def test_cv_extreme_aspect_ratios():
    """Verify extreme panoramic and vertical aspect ratios are handled without crashing."""
    extractor = ImageFeatureExtractor()

    # Panoramic aspect ratio
    pano = np.random.randint(0, 255, size=(50, 1000, 3), dtype=np.uint8)
    feat_pano = extractor.extract_features(pano)
    assert len(feat_pano.to_vector()) == 15

    # Tall vertical banner aspect ratio
    tall = np.random.randint(0, 255, size=(1000, 50, 3), dtype=np.uint8)
    feat_tall = extractor.extract_features(tall)
    assert len(feat_tall.to_vector()) == 15
