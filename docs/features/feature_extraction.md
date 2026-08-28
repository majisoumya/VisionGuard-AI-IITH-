# Computer Vision Feature Extraction Engine

This document provides a comprehensive technical breakdown of the 15 quantitative computer vision metrics computed by `ImageFeatureExtractor` in VisionGuard AI.

---

## 📐 Overview of Extracted Features

The `ImageFeatureExtractor` transforms raw image matrices into a 15-dimensional numerical feature vector:

$$\mathbf{x} = \begin{bmatrix} f_{\text{laplacian\_var}} \\ f_{\text{tenengrad}} \\ f_{\text{mean\_brightness}} \\ f_{\text{brightness\_std}} \\ f_{\text{dark\_pixel\_ratio}} \\ f_{\text{bright\_pixel\_ratio}} \\ f_{\text{dynamic\_range}} \\ f_{\text{contrast\_rms}} \\ f_{\text{michelson\_contrast}} \\ f_{\text{noise\_estimate}} \\ f_{\text{mean\_saturation}} \\ f_{\text{saturation\_std}} \\ f_{\text{colorfulness}} \\ f_{\text{entropy}} \\ f_{\text{edge\_density}} \end{bmatrix} \in \mathbb{R}^{15}$$

---

## 1. 🔍 Sharpness Metrics

### 1.1 Variance of Laplacian (`laplacian_variance`)
* **Mathematical Theory**:
  The Laplacian operator $\nabla^2 I$ computes the second spatial derivative of the grayscale image $I(x, y)$:
  $$\nabla^2 I = \frac{\partial^2 I}{\partial x^2} + \frac{\partial^2 I}{\partial y^2}$$
  In discrete image processing, this is implemented using a 2D convolution with the $3 \times 3$ discrete Laplacian kernel:
  $$K_{\text{Laplacian}} = \begin{bmatrix} 0 & 1 & 0 \\ 1 & -4 & 1 \\ 0 & 1 & 0 \end{bmatrix}$$
  The variance of the response reflects edge sharpness and high-frequency content:
  $$\text{Var}(\nabla^2 I) = \frac{1}{N} \sum_{x, y} \left( (\nabla^2 I)(x, y) - \overline{\nabla^2 I} \right)^2$$
* **Interpretation**:
  - Blurry images produce smooth transitions with near-zero second derivatives ($\text{Var} < 50$).
  - Sharp, in-focus images have prominent edge transitions with large Laplacian responses ($\text{Var} > 150$).
* **Code Implementation**:
  ```python
  laplacian = cv2.Laplacian(gray, cv2.CV_64F)
  laplacian_variance = float(laplacian.var())
  ```

---

### 1.2 Tenengrad Gradient (`tenengrad_gradient`)
* **Mathematical Theory**:
  The Tenengrad criterion calculates the mean squared gradient magnitude across the image using horizontal ($G_x$) and vertical ($G_y$) Sobel convolution operators:
  $$G_x = I * S_x, \quad G_y = I * S_y$$
  $$S_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}, \quad S_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}$$
  $$\text{Tenengrad} = \frac{1}{W \times H} \sum_{x, y} \left( G_x(x, y)^2 + G_y(x, y)^2 \right)$$
* **Interpretation**:
  Measures micro-contrast and directional high-frequency gradients.
* **Code Implementation**:
  ```python
  sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
  sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
  tenengrad_gradient = float(np.mean(sobel_x**2 + sobel_y**2))
  ```

---

## 2. ☀️ Brightness and Exposure Metrics

### 2.1 Mean Brightness (`mean_brightness`) & Standard Deviation (`brightness_std`)
* **Formulation**:
  $$\mu_I = \frac{1}{N} \sum_{x, y} I(x, y), \quad \sigma_I = \sqrt{\frac{1}{N} \sum_{x, y} (I(x, y) - \mu_I)^2}$$
* **Code Implementation**:
  ```python
  mean_brightness = float(np.mean(gray))
  brightness_std = float(np.std(gray))
  ```

---

### 2.2 Dark & Bright Pixel Ratios (`dark_pixel_ratio`, `bright_pixel_ratio`)
* **Formulation**:
  Detects sensor clipping in deep shadows ($< 30$) and blown highlights ($> 225$):
  $$\text{Ratio}_{\text{dark}} = \frac{1}{N} \sum_{x, y} \mathbf{1}_{\{I(x, y) < 30\}}$$
  $$\text{Ratio}_{\text{bright}} = \frac{1}{N} \sum_{x, y} \mathbf{1}_{\{I(x, y) > 225\}}$$
* **Code Implementation**:
  ```python
  dark_pixel_ratio = float(np.sum(gray < 30) / total_pixels)
  bright_pixel_ratio = float(np.sum(gray > 225) / total_pixels)
  ```

---

### 2.3 Dynamic Range (`dynamic_range`)
* **Formulation**:
  Robust effective dynamic range between 99th percentile ($P_{99}$) and 1st percentile ($P_{1}$):
  $$\text{DR} = P_{99}(I) - P_{1}(I) \in [0, 255]$$
* **Code Implementation**:
  ```python
  p99 = float(np.percentile(gray, 99))
  p1 = float(np.percentile(gray, 1))
  dynamic_range = float(p99 - p1)
  ```

---

## 3. 🌓 Contrast Metrics

### 3.1 RMS Contrast (`contrast_rms`)
* **Formulation**:
  Root-Mean-Square contrast evaluates standard deviation of luminance:
  $$\text{RMS} = \sigma_I$$

### 3.2 Michelson Contrast (`michelson_contrast`)
* **Formulation**:
  $$\text{Michelson} = \frac{P_{99} - P_1}{P_{99} + P_1 + \epsilon} \in [0.0, 1.0]$$
* **Code Implementation**:
  ```python
  michelson_contrast = float((p99 - p1) / (p99 + p1 + 1e-6))
  ```

---

## 4. 📻 Noise Estimation Metric (`noise_estimate`)

### Fast Laplacian Noise Variance Estimator (Immerkaer, 1996)
* **Mathematical Theory**:
  Rather than assuming homogeneous regions, J. Immerkaer's algorithm convolves the image with a zero-sum, edge-insensitive $3 \times 3$ kernel $M$:
  $$M = \begin{bmatrix} 1 & -2 & 1 \\ -2 & 4 & -2 \\ 1 & -2 & 1 \end{bmatrix}$$
  The noise standard deviation $\sigma_n$ is estimated as:
  $$\sigma_n = \sqrt{\frac{\pi}{2}} \cdot \frac{1}{6(W - 2)(H - 2)} \sum_{x=2}^{W-1} \sum_{y=2}^{H-1} |(I * M)(x, y)|$$
* **Code Implementation**:
  ```python
  kernel = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float64)
  convolved = cv2.filter2D(gray.astype(np.float64), -1, kernel)
  cropped = convolved[1:height-1, 1:width-1]
  sum_abs = np.sum(np.abs(cropped))
  noise_estimate = float(math.sqrt(math.pi / 2.0) * (sum_abs / (6.0 * (width - 2) * (height - 2))))
  ```

---

## 5. 🎨 Color Metrics

### 5.1 HSV Saturation (`mean_saturation`, `saturation_std`)
* Extracted from the $S$-channel in the HSV color representation ($S \in [0, 1]$).
* Grayscale images evaluate to `0.0`.

### 5.2 Hasler-Süsstrunk Colorfulness Metric (`colorfulness`)
* **Mathematical Theory**:
  Transforms RGB to opponent color spaces:
  $$\text{rg} = R - G, \quad \text{yb} = \frac{1}{2}(R + G) - B$$
  $$\text{Colorfulness} = \sqrt{\sigma_{\text{rg}}^2 + \sigma_{\text{yb}}^2} + 0.3 \cdot \sqrt{\mu_{\text{rg}}^2 + \mu_{\text{yb}}^2}$$
* **Code Implementation**:
  ```python
  rg = np.abs(r_ch - g_ch)
  yb = np.abs(0.5 * (r_ch + g_ch) - b_ch)
  std_root = math.sqrt(np.std(rg)**2 + np.std(yb)**2)
  mean_root = math.sqrt(np.mean(rg)**2 + np.mean(yb)**2)
  colorfulness = float(std_root + 0.3 * mean_root)
  ```

---

## 6. 🧠 Texture and Information Metrics

### 6.1 Shannon Entropy (`entropy`)
* **Mathematical Theory**:
  Evaluates the information density of the normalized 256-bin intensity histogram $p$:
  $$H(I) = -\sum_{i=0}^{255} p(i) \log_2 p(i) \quad (p(i) > 0)$$
  Maximum value is $8.0$ bits/pixel (uniform random distribution). Flat images approach $0.0$.
* **Code Implementation**:
  ```python
  hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
  prob_dist = hist / float(total_pixels)
  non_zero = prob_dist[prob_dist > 0]
  entropy = float(-np.sum(non_zero * np.log2(non_zero)))
  ```

### 6.2 Canny Edge Density (`edge_density`)
* Ratio of edge pixels detected via Canny double-thresholding ($\text{threshold}_1 = 50, \text{threshold}_2 = 150$) over total pixels.
* **Code Implementation**:
  ```python
  edges = cv2.Canny(gray, threshold1=50, threshold2=150)
  edge_density = float(np.sum(edges > 0) / total_pixels)
  ```
