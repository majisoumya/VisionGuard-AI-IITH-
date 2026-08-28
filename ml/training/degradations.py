import io
import math
from typing import Dict, Any, Tuple
import cv2
import numpy as np
from PIL import Image


class ImageDegradationEngine:
    """
    Applies mathematically controlled visual quality degradations across
    sharpness, exposure, noise, and complex corruptions with deterministic parameters.
    """

    @staticmethod
    def apply_blur(img: np.ndarray, severity: str, rng: np.random.RandomState) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Applies controlled Gaussian blur to simulate camera defocus or motion.
        """
        if severity == "low":
            ksize = 5
            sigma = float(rng.uniform(1.5, 2.2))
        elif severity == "medium":
            ksize = 11
            sigma = float(rng.uniform(3.5, 5.0))
        elif severity == "high":
            ksize = 21
            sigma = float(rng.uniform(7.5, 10.5))
        else:
            ksize = 3
            sigma = 1.0

        blurred = cv2.GaussianBlur(img, (ksize, ksize), sigmaX=sigma, sigmaY=sigma)
        params = {"kernel_size": ksize, "sigma": round(sigma, 3)}
        return blurred, params

    @staticmethod
    def apply_underexposure(img: np.ndarray, severity: str, rng: np.random.RandomState) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Applies non-linear gamma curve and linear scaling to simulate deep underexposure.
        """
        if severity == "low":
            factor = float(rng.uniform(0.60, 0.70))
            gamma = float(rng.uniform(1.5, 1.8))
        elif severity == "medium":
            factor = float(rng.uniform(0.35, 0.45))
            gamma = float(rng.uniform(2.2, 2.8))
        elif severity == "high":
            factor = float(rng.uniform(0.15, 0.25))
            gamma = float(rng.uniform(3.5, 4.5))
        else:
            factor = 0.8
            gamma = 1.2

        # Convert to float [0, 1]
        norm = img.astype(np.float32) / 255.0
        # Apply gamma curve (darkening)
        gamma_corrected = np.power(norm, gamma)
        # Apply linear scaling
        scaled = gamma_corrected * factor
        output = np.clip(scaled * 255.0, 0, 255).astype(np.uint8)
        
        params = {"brightness_factor": round(factor, 3), "gamma": round(gamma, 3)}
        return output, params

    @staticmethod
    def apply_overexposure(img: np.ndarray, severity: str, rng: np.random.RandomState) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Simulates overexposure and severe highlight clipping.
        """
        if severity == "low":
            factor = float(rng.uniform(1.30, 1.45))
            bias = float(rng.uniform(20, 35))
        elif severity == "medium":
            factor = float(rng.uniform(1.65, 1.90))
            bias = float(rng.uniform(45, 65))
        elif severity == "high":
            factor = float(rng.uniform(2.20, 2.60))
            bias = float(rng.uniform(75, 105))
        else:
            factor = 1.2
            bias = 15.0

        augmented = img.astype(np.float32) * factor + bias
        output = np.clip(augmented, 0, 255).astype(np.uint8)
        
        params = {"gain_factor": round(factor, 3), "bias": round(bias, 1)}
        return output, params

    @staticmethod
    def apply_noise(img: np.ndarray, severity: str, rng: np.random.RandomState) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Injects zero-mean Gaussian sensor noise.
        """
        if severity == "low":
            sigma = float(rng.uniform(10.0, 15.0))
        elif severity == "medium":
            sigma = float(rng.uniform(25.0, 35.0))
        elif severity == "high":
            sigma = float(rng.uniform(50.0, 65.0))
        else:
            sigma = 5.0

        noise = rng.normal(0, sigma, img.shape).astype(np.float32)
        noisy = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
        
        params = {"noise_sigma": round(sigma, 2)}
        return noisy, params

    @staticmethod
    def apply_severe_degradation(img: np.ndarray, severity: str, rng: np.random.RandomState) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Applies compound multi-modal degradations: blur + noise + aggressive JPEG compression + resolution downsampling.
        """
        h, w = img.shape[:2]
        current = img.copy()
        
        if severity == "low":
            ksize = 7
            sigma = float(rng.uniform(2.0, 3.0))
            noise_sigma = float(rng.uniform(15.0, 20.0))
            jpeg_quality = int(rng.randint(25, 40))
            downscale = 0.75
        elif severity == "medium":
            ksize = 13
            sigma = float(rng.uniform(4.0, 6.0))
            noise_sigma = float(rng.uniform(30.0, 40.0))
            jpeg_quality = int(rng.randint(15, 25))
            downscale = 0.50
        elif severity == "high":
            ksize = 21
            sigma = float(rng.uniform(7.0, 10.0))
            noise_sigma = float(rng.uniform(50.0, 70.0))
            jpeg_quality = int(rng.randint(5, 12))
            downscale = 0.25
        else:
            ksize = 5
            sigma = 1.5
            noise_sigma = 10.0
            jpeg_quality = 50
            downscale = 1.0

        # 1. Blur
        current = cv2.GaussianBlur(current, (ksize, ksize), sigmaX=sigma, sigmaY=sigma)
        
        # 2. Downscale and upscale (pixelation)
        if downscale < 1.0:
            small_w, small_h = max(8, int(w * downscale)), max(8, int(h * downscale))
            down = cv2.resize(current, (small_w, small_h), interpolation=cv2.INTER_AREA)
            current = cv2.resize(down, (w, h), interpolation=cv2.INTER_NEAREST)

        # 3. Add Noise
        noise = rng.normal(0, noise_sigma, current.shape).astype(np.float32)
        current = np.clip(current.astype(np.float32) + noise, 0, 255).astype(np.uint8)

        # 4. Aggressive JPEG compression artifacts
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality]
        _, encimg = cv2.imencode('.jpg', current, encode_param)
        current = cv2.imdecode(encimg, cv2.IMREAD_COLOR)

        params = {
            "blur_kernel": ksize,
            "blur_sigma": round(sigma, 2),
            "downscale_ratio": downscale,
            "noise_sigma": round(noise_sigma, 2),
            "jpeg_quality": jpeg_quality,
        }
        return current, params

    @classmethod
    def apply_transformation(
        cls,
        img: np.ndarray,
        transformation_type: str,
        severity: str,
        rng: np.random.RandomState
    ) -> Tuple[np.ndarray, Dict[str, Any], str, float]:
        """
        Dispatches transformation and returns:
        (transformed_image, params, quality_label, ground_truth_quality_score)
        """
        transformation_type = transformation_type.lower()
        severity = severity.lower()

        if transformation_type == "clean":
            return img.copy(), {"type": "none"}, "Good", 95.0

        if transformation_type == "blur":
            transformed, params = cls.apply_blur(img, severity, rng)
            scores = {"low": 72.0, "medium": 48.0, "high": 22.0}
            labels = {"low": "Fair", "medium": "Poor", "high": "Degraded"}
            return transformed, params, labels.get(severity, "Fair"), scores.get(severity, 50.0)

        if transformation_type == "underexposure":
            transformed, params = cls.apply_underexposure(img, severity, rng)
            scores = {"low": 70.0, "medium": 45.0, "high": 18.0}
            labels = {"low": "Fair", "medium": "Poor", "high": "Degraded"}
            return transformed, params, labels.get(severity, "Fair"), scores.get(severity, 50.0)

        if transformation_type == "overexposure":
            transformed, params = cls.apply_overexposure(img, severity, rng)
            scores = {"low": 68.0, "medium": 42.0, "high": 15.0}
            labels = {"low": "Fair", "medium": "Poor", "high": "Degraded"}
            return transformed, params, labels.get(severity, "Fair"), scores.get(severity, 50.0)

        if transformation_type == "noise":
            transformed, params = cls.apply_noise(img, severity, rng)
            scores = {"low": 74.0, "medium": 50.0, "high": 25.0}
            labels = {"low": "Fair", "medium": "Poor", "high": "Degraded"}
            return transformed, params, labels.get(severity, "Fair"), scores.get(severity, 50.0)

        if transformation_type == "severe_degradation":
            transformed, params = cls.apply_severe_degradation(img, severity, rng)
            scores = {"low": 40.0, "medium": 20.0, "high": 5.0}
            labels = {"low": "Poor", "medium": "Degraded", "high": "Degraded"}
            return transformed, params, labels.get(severity, "Degraded"), scores.get(severity, 15.0)

        raise ValueError(f"Unknown transformation type: {transformation_type}")
