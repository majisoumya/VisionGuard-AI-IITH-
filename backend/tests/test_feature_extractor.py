import numpy as np
import cv2
import pytest

from app.ml.feature_extractor import ImageFeatureExtractor, ImageFeatures


def create_checkerboard(size=200, block_size=20) -> np.ndarray:
    """Creates a high-contrast sharp checkerboard pattern."""
    img = np.zeros((size, size), dtype=np.uint8)
    for i in range(0, size, block_size):
        for j in range(0, size, block_size):
            if (i // block_size + j // block_size) % 2 == 0:
                img[i:i+block_size, j:j+block_size] = 255
    return img


def test_sharp_vs_blurry_detection():
    """Verify that blurring an image significantly decreases sharpness metrics."""
    sharp_img = create_checkerboard(size=200, block_size=20)
    blurred_img = cv2.GaussianBlur(sharp_img, (21, 21), sigmaX=10)

    sharp_features = ImageFeatureExtractor.extract_features(sharp_img)
    blur_features = ImageFeatureExtractor.extract_features(blurred_img)

    # Sharp image must have much higher Laplacian variance and Tenengrad gradient
    assert sharp_features.laplacian_variance > blur_features.laplacian_variance * 5
    assert sharp_features.tenengrad_gradient > blur_features.tenengrad_gradient * 5
    assert sharp_features.edge_density > blur_features.edge_density


def test_exposure_metrics():
    """Verify dark and bright pixel ratios on underexposed and overexposed images."""
    # Underexposed dark image (mostly intensity 15, some 25)
    dark_img = np.full((100, 100), 15, dtype=np.uint8)
    dark_img[:30, :30] = 5

    # Overexposed bright image (mostly intensity 245)
    bright_img = np.full((100, 100), 245, dtype=np.uint8)
    bright_img[:30, :30] = 255

    dark_features = ImageFeatureExtractor.extract_features(dark_img)
    bright_features = ImageFeatureExtractor.extract_features(bright_img)

    assert dark_features.mean_brightness < 30.0
    assert dark_features.dark_pixel_ratio == 1.0
    assert dark_features.bright_pixel_ratio == 0.0

    assert bright_features.mean_brightness > 240.0
    assert bright_features.bright_pixel_ratio == 1.0
    assert bright_features.dark_pixel_ratio == 0.0


def test_noise_estimation():
    """Verify that adding Gaussian noise increases the noise_estimate metric."""
    clean_img = np.full((200, 200), 128, dtype=np.uint8)
    
    # Add Gaussian noise
    noise = np.random.normal(0, 25, (200, 200))
    noisy_img = np.clip(clean_img.astype(np.float64) + noise, 0, 255).astype(np.uint8)

    clean_features = ImageFeatureExtractor.extract_features(clean_img)
    noisy_features = ImageFeatureExtractor.extract_features(noisy_img)

    assert clean_features.noise_estimate < 1.0
    assert noisy_features.noise_estimate > 15.0


def test_color_vs_grayscale_features():
    """Verify that grayscale inputs yield zero saturation/colorfulness while color inputs yield positive values."""
    # 2D grayscale
    gray_img = np.random.randint(50, 200, (100, 100), dtype=np.uint8)
    gray_features = ImageFeatureExtractor.extract_features(gray_img)

    assert gray_features.mean_saturation == 0.0
    assert gray_features.colorfulness == 0.0

    # 3D RGB vivid color image (Red channel only)
    color_img = np.zeros((100, 100, 3), dtype=np.uint8)
    color_img[:, :, 2] = 255  # Full Red in BGR

    color_features = ImageFeatureExtractor.extract_features(color_img)
    assert color_features.mean_saturation > 0.9
    assert color_features.colorfulness > 50.0


def test_contrast_metrics():
    """Verify RMS contrast and Michelson contrast on low vs high contrast images."""
    # Flat low contrast image (all pixels 128)
    flat_img = np.full((100, 100), 128, dtype=np.uint8)
    
    # High contrast image (50% 0, 50% 255)
    high_contrast_img = np.zeros((100, 100), dtype=np.uint8)
    high_contrast_img[:50, :] = 255

    flat_features = ImageFeatureExtractor.extract_features(flat_img)
    high_features = ImageFeatureExtractor.extract_features(high_contrast_img)

    assert flat_features.contrast_rms == 0.0
    assert flat_features.michelson_contrast == 0.0

    assert high_features.contrast_rms > 100.0
    assert high_features.michelson_contrast > 0.95


def test_feature_vector_serialization():
    """Verify that ImageFeatures converts cleanly to vector and dictionary."""
    sample_img = np.random.randint(0, 255, (150, 150, 3), dtype=np.uint8)
    features = ImageFeatureExtractor.extract_features(sample_img)

    feature_dict = features.to_dict()
    assert isinstance(feature_dict, dict)
    assert len(feature_dict) == 15
    assert "laplacian_variance" in feature_dict
    assert "entropy" in feature_dict

    vector = features.to_vector()
    assert isinstance(vector, np.ndarray)
    assert vector.shape == (15,)
    assert vector.dtype == np.float64
    assert len(ImageFeatures.feature_names()) == 15
