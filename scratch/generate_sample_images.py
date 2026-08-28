import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

# Output directory
output_dir = Path("sample_images")
output_dir.mkdir(exist_ok=True)

# Generate a high-contrast base scene (architectural scene with geometry & text)
h, w = 600, 800
base = np.zeros((h, w, 3), dtype=np.uint8)

# Background gradient
for y in range(h):
    c = int(120 + 80 * np.sin(y / 100.0))
    base[y, :] = (c, int(c * 0.9), int(c * 1.1))

# Geometric structures & patterns
cv2.rectangle(base, (60, 60), (320, 520), (45, 60, 180), -1)
cv2.rectangle(base, (360, 100), (740, 480), (180, 120, 40), -1)
for i in range(10):
    cv2.line(base, (80, 100 + i * 40), (300, 100 + i * 40), (240, 240, 240), 2)
    cv2.circle(base, (550, 290), 20 + i * 12, (220, 220, 220), 2)

# High-frequency text details
cv2.putText(base, "VISIONGUARD AI", (90, 90), cv2.FONT_HERSHEY_DUPLEX, 0.9, (255, 255, 255), 2)
cv2.putText(base, "OPTICAL TEST PATTERN", (380, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
cv2.putText(base, "ISO 12233 RESOLUTION TARGET", (380, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

# 1. Clean / Acceptable Image
cv2.imwrite(str(output_dir / "01_clean_acceptable.jpg"), base, [cv2.IMWRITE_JPEG_QUALITY, 95])

# 2. Blur / Defocus Image
blurred = cv2.GaussianBlur(base, (25, 25), 6.0)
cv2.imwrite(str(output_dir / "02_optical_blur.jpg"), blurred, [cv2.IMWRITE_JPEG_QUALITY, 95])

# 3. Sensor Noise Image
noise = np.random.normal(0, 35, base.shape).astype(np.float32)
noisy = np.clip(base.astype(np.float32) + noise, 0, 255).astype(np.uint8)
cv2.imwrite(str(output_dir / "03_sensor_noise.jpg"), noisy, [cv2.IMWRITE_JPEG_QUALITY, 95])

# 4. Underexposed Image (Dark)
underexposed = np.clip(base.astype(np.float32) * 0.25, 0, 255).astype(np.uint8)
cv2.imwrite(str(output_dir / "04_underexposed_dark.jpg"), underexposed, [cv2.IMWRITE_JPEG_QUALITY, 95])

# 5. Overexposed Image (Bright / Clipped)
overexposed = np.clip(base.astype(np.float32) * 2.2 + 40, 0, 255).astype(np.uint8)
cv2.imwrite(str(output_dir / "05_overexposed_bright.jpg"), overexposed, [cv2.IMWRITE_JPEG_QUALITY, 95])

# 6. Severe Degradation (Blur + Noise + Aggressive JPEG Compression)
severe_temp = cv2.GaussianBlur(base, (15, 15), 4.0)
severe_noise = np.random.normal(0, 30, severe_temp.shape).astype(np.float32)
severe_combined = np.clip(severe_temp.astype(np.float32) + severe_noise, 0, 255).astype(np.uint8)
# Downsample and upsample
small = cv2.resize(severe_combined, (200, 150), interpolation=cv2.INTER_LINEAR)
upscaled = cv2.resize(small, (800, 600), interpolation=cv2.INTER_NEAREST)
cv2.imwrite(str(output_dir / "06_severe_degradation.jpg"), upscaled, [cv2.IMWRITE_JPEG_QUALITY, 15])

print("Generated 6 reference sample images in sample_images/")
