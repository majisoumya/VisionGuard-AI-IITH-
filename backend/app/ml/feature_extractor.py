import io
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Union, Any

import cv2
import numpy as np
from PIL import Image


@dataclass
class ImageFeatures:
    """
    Extracted computer vision features for image quality assessment.
    """
    # Sharpness
    laplacian_variance: float
    tenengrad_gradient: float
    
    # Brightness and Exposure
    mean_brightness: float
    brightness_std: float
    dark_pixel_ratio: float
    bright_pixel_ratio: float
    dynamic_range: float
    
    # Contrast
    contrast_rms: float
    michelson_contrast: float
    
    # Noise
    noise_estimate: float
    
    # Color
    mean_saturation: float
    saturation_std: float
    colorfulness: float
    
    # Texture & Information
    entropy: float
    edge_density: float

    def to_dict(self) -> Dict[str, float]:
        """Convert features to a dictionary of rounded float values."""
        return {k: round(float(v), 5) for k, v in asdict(self).items()}

    def to_vector(self) -> np.ndarray:
        """Convert features to an ordered 1D numpy array vector for ML models."""
        return np.array([
            self.laplacian_variance,
            self.tenengrad_gradient,
            self.mean_brightness,
            self.brightness_std,
            self.dark_pixel_ratio,
            self.bright_pixel_ratio,
            self.dynamic_range,
            self.contrast_rms,
            self.michelson_contrast,
            self.noise_estimate,
            self.mean_saturation,
            self.saturation_std,
            self.colorfulness,
            self.entropy,
            self.edge_density,
        ], dtype=np.float64)

    @classmethod
    def feature_names(cls) -> List[str]:
        """Returns the ordered list of feature attribute names."""
        return [
            "laplacian_variance",
            "tenengrad_gradient",
            "mean_brightness",
            "brightness_std",
            "dark_pixel_ratio",
            "bright_pixel_ratio",
            "dynamic_range",
            "contrast_rms",
            "michelson_contrast",
            "noise_estimate",
            "mean_saturation",
            "saturation_std",
            "colorfulness",
            "entropy",
            "edge_density",
        ]


class ImageFeatureExtractor:
    """
    Modular, high-performance Computer Vision feature extraction engine
    built on OpenCV and NumPy. Operates locally with zero external API dependencies.
    """

    # Immerkaer fast noise estimation 3x3 kernel
    _NOISE_KERNEL = np.array([
        [1, -2, 1],
        [-2, 4, -2],
        [1, -2, 1]
    ], dtype=np.float64)

    @classmethod
    def load_image(cls, source: Union[str, Path, bytes, np.ndarray]) -> np.ndarray:
        """
        Loads an image from a filepath, raw bytes, or numpy array into a standard BGR numpy matrix.
        """
        if isinstance(source, np.ndarray):
            return source

        if isinstance(source, (str, Path)):
            path_str = str(source)
            # Use imdecode to avoid Windows unicode path limitations
            with open(path_str, "rb") as f:
                content = f.read()
            arr = np.frombuffer(content, np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
            if img is None:
                raise ValueError(f"Failed to decode image from path: {path_str}")
            return img

        if isinstance(source, (bytes, bytearray)):
            arr = np.frombuffer(source, np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
            if img is None:
                raise ValueError("Failed to decode image from raw bytes")
            return img

        raise TypeError(f"Unsupported image input type: {type(source)}")

    @classmethod
    def extract_features(cls, source: Union[str, Path, bytes, np.ndarray]) -> ImageFeatures:
        """
        Extracts comprehensive visual quality features from an image.
        Supports both color and grayscale images.
        """
        img = cls.load_image(source)

        # Normalize dimensions and channels
        if img.ndim == 2:
            gray = img
            is_color = False
            bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        elif img.ndim == 3 and img.shape[2] == 4:
            # BGRA -> BGR
            bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            is_color = True
        elif img.ndim == 3 and img.shape[2] == 3:
            bgr = img
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            is_color = True
        else:
            raise ValueError(f"Unexpected image shape: {img.shape}")

        height, width = gray.shape
        total_pixels = height * width

        # Ensure non-empty pixel array
        if total_pixels == 0:
            raise ValueError("Image has 0 dimensions")

        # -------------------------------------------------------------
        # 1. SHARPNESS FEATURES
        # -------------------------------------------------------------
        # Variance of Laplacian: Measure of 2nd-order spatial derivative energy
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        laplacian_variance = float(laplacian.var())

        # Tenengrad Gradient: Mean squared Sobel magnitude
        sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        tenengrad_gradient = float(np.mean(sobel_x**2 + sobel_y**2))

        # -------------------------------------------------------------
        # 2. BRIGHTNESS & EXPOSURE FEATURES
        # -------------------------------------------------------------
        mean_brightness = float(np.mean(gray))
        brightness_std = float(np.std(gray))

        # Thresholds: Dark pixels (< 30) and Bright/Clipped pixels (> 225)
        dark_pixel_count = int(np.sum(gray < 30))
        bright_pixel_count = int(np.sum(gray > 225))
        dark_pixel_ratio = float(dark_pixel_count / total_pixels)
        bright_pixel_ratio = float(bright_pixel_count / total_pixels)

        p99 = float(np.percentile(gray, 99))
        p1 = float(np.percentile(gray, 1))
        dynamic_range = float(p99 - p1)

        # -------------------------------------------------------------
        # 3. CONTRAST FEATURES
        # -------------------------------------------------------------
        contrast_rms = brightness_std  # RMS contrast equals pixel intensity standard deviation
        michelson_contrast = float((p99 - p1) / (p99 + p1 + 1e-6))

        # -------------------------------------------------------------
        # 4. NOISE ESTIMATION
        # -------------------------------------------------------------
        # Immerkaer's fast Laplacian noise variance estimation
        # sigma_n = sqrt(pi / 2) * sum(|I * N|) / (6 * (W - 2) * (H - 2))
        if height > 2 and width > 2:
            convolved = cv2.filter2D(gray.astype(np.float64), -1, cls._NOISE_KERNEL)
            # Crop 1-pixel boundary
            cropped = convolved[1:height-1, 1:width-1]
            sum_abs = np.sum(np.abs(cropped))
            noise_estimate = float(math.sqrt(math.pi / 2.0) * (sum_abs / (6.0 * (width - 2) * (height - 2))))
        else:
            noise_estimate = 0.0

        # -------------------------------------------------------------
        # 5. COLOR FEATURES
        # -------------------------------------------------------------
        if is_color:
            hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
            saturation = hsv[:, :, 1].astype(np.float64) / 255.0  # Normalize to [0, 1]
            mean_saturation = float(np.mean(saturation))
            saturation_std = float(np.std(saturation))

            # Hasler & Süsstrunk Colorfulness Metric
            # R, G, B channels
            b_ch, g_ch, r_ch = bgr[:, :, 0].astype(np.float64), bgr[:, :, 1].astype(np.float64), bgr[:, :, 2].astype(np.float64)
            rg = np.abs(r_ch - g_ch)
            yb = np.abs(0.5 * (r_ch + g_ch) - b_ch)
            
            std_rg = np.std(rg)
            std_yb = np.std(yb)
            mean_rg = np.mean(rg)
            mean_yb = np.mean(yb)
            
            std_root = math.sqrt(std_rg**2 + std_yb**2)
            mean_root = math.sqrt(mean_rg**2 + mean_yb**2)
            colorfulness = float(std_root + 0.3 * mean_root)
        else:
            mean_saturation = 0.0
            saturation_std = 0.0
            colorfulness = 0.0

        # -------------------------------------------------------------
        # 6. TEXTURE & INFORMATION FEATURES
        # -------------------------------------------------------------
        # Shannon entropy from 256-bin histogram
        hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
        prob_dist = hist / float(total_pixels)
        non_zero_probs = prob_dist[prob_dist > 0]
        entropy = float(-np.sum(non_zero_probs * np.log2(non_zero_probs)))

        # Canny edge density (ratio of detected edge pixels to total pixels)
        edges = cv2.Canny(gray, threshold1=50, threshold2=150)
        edge_pixel_count = int(np.sum(edges > 0))
        edge_density = float(edge_pixel_count / total_pixels)

        return ImageFeatures(
            laplacian_variance=laplacian_variance,
            tenengrad_gradient=tenengrad_gradient,
            mean_brightness=mean_brightness,
            brightness_std=brightness_std,
            dark_pixel_ratio=dark_pixel_ratio,
            bright_pixel_ratio=bright_pixel_ratio,
            dynamic_range=dynamic_range,
            contrast_rms=contrast_rms,
            michelson_contrast=michelson_contrast,
            noise_estimate=noise_estimate,
            mean_saturation=mean_saturation,
            saturation_std=saturation_std,
            colorfulness=colorfulness,
            entropy=entropy,
            edge_density=edge_density,
        )
