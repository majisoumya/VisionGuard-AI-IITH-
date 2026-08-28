import math
from pathlib import Path
from typing import List
import cv2
import numpy as np


class SyntheticSourceGenerator:
    """
    Generates diverse, high-frequency, complex clean source images
    (circuits, architectural geometry, text documents, natural scene simulations, textured surfaces).
    """

    @staticmethod
    def generate_circuit_pattern(size=(512, 512), seed=101) -> np.ndarray:
        rng = np.random.RandomState(seed)
        h, w = size
        img = np.full((h, w, 3), 30, dtype=np.uint8)  # Dark green/black PCB base
        img[:, :, 1] = 70

        # Draw grid lines and copper traces
        for _ in range(35):
            x1, y1 = rng.randint(20, w - 20), rng.randint(20, h - 20)
            length = rng.randint(40, 180)
            direction = rng.choice([0, 45, 90, 135])
            rad = math.radians(direction)
            x2 = int(np.clip(x1 + length * math.cos(rad), 10, w - 10))
            y2 = int(np.clip(y1 + length * math.sin(rad), 10, h - 10))
            
            # Gold / copper trace
            color = (rng.randint(30, 60), rng.randint(180, 220), rng.randint(220, 255))
            cv2.line(img, (x1, y1), (x2, y2), color, thickness=rng.choice([2, 3, 4]))
            
            # Solder pads / vias
            cv2.circle(img, (x1, y1), rng.randint(4, 7), (180, 220, 255), -1)
            cv2.circle(img, (x2, y2), rng.randint(4, 7), (180, 220, 255), -1)

        # Microchips (ICs)
        for _ in range(4):
            cx, cy = rng.randint(80, w - 80), rng.randint(80, h - 80)
            cw, ch = rng.randint(40, 90), rng.randint(40, 90)
            cv2.rectangle(img, (cx, cy), (cx + cw, cy + ch), (15, 15, 15), -1)
            # Pins
            for px in range(cx + 4, cx + cw - 4, 8):
                cv2.line(img, (px, cy - 4), (px, cy), (200, 200, 200), 2)
                cv2.line(img, (px, cy + ch), (px, cy + ch + 4), (200, 200, 200), 2)

        return img

    @staticmethod
    def generate_landscape_pattern(size=(512, 512), seed=102) -> np.ndarray:
        rng = np.random.RandomState(seed)
        h, w = size
        img = np.zeros((h, w, 3), dtype=np.uint8)

        # Sky gradient
        sky_top = np.array([235, 160, 60], dtype=np.float32)    # Blue
        sky_bottom = np.array([245, 230, 180], dtype=np.float32) # Horizon haze
        for y in range(h // 2):
            alpha = y / float(h // 2)
            color = (1.0 - alpha) * sky_top + alpha * sky_bottom
            img[y, :] = color.astype(np.uint8)

        # Mountain silhouette
        pts = [[0, h // 2]]
        curr_y = h // 2
        for x in range(0, w, 20):
            curr_y += rng.randint(-18, 18)
            curr_y = np.clip(curr_y, h // 3, h // 2 + 50)
            pts.append([x, curr_y])
        pts.append([w, h // 2 + 50])
        pts.append([w, h])
        pts.append([0, h])
        cv2.fillPoly(img, [np.array(pts)], (40, 70, 50))

        # Foreground fields with textured bands
        for y in range(h // 2 + 50, h):
            alpha = (y - (h // 2 + 50)) / float(h // 2 - 50)
            img[y, :] = [int(30 + alpha * 30), int(130 + alpha * 50), int(40 + alpha * 40)]

        return img

    @staticmethod
    def generate_document_text_pattern(size=(512, 512), seed=103) -> np.ndarray:
        rng = np.random.RandomState(seed)
        h, w = size
        img = np.full((h, w, 3), 250, dtype=np.uint8) # Paper background

        # Header bar
        cv2.rectangle(img, (40, 30), (w - 40, 65), (200, 70, 30), -1)
        
        # Text simulation lines
        curr_y = 90
        while curr_y < h - 40:
            line_height = rng.choice([6, 8, 10])
            line_w = rng.randint(w // 2, w - 80)
            
            # Words in line
            curr_x = 40
            while curr_x < line_w:
                word_w = rng.randint(20, 60)
                if curr_x + word_w > line_w:
                    break
                cv2.rectangle(img, (curr_x, curr_y), (curr_x + word_w, curr_y + line_height), (40, 40, 40), -1)
                curr_x += word_w + rng.randint(6, 14)
                
            curr_y += line_height + rng.randint(12, 18)

        return img

    @staticmethod
    def generate_geometric_architecture_pattern(size=(512, 512), seed=104) -> np.ndarray:
        rng = np.random.RandomState(seed)
        h, w = size
        img = np.full((h, w, 3), 220, dtype=np.uint8)

        # Draw grid blocks and building facades
        step = 40
        for x in range(20, w - 20, step):
            for y in range(20, h - 20, step):
                if rng.rand() > 0.3:
                    color = (rng.randint(60, 180), rng.randint(70, 190), rng.randint(80, 200))
                    cv2.rectangle(img, (x, y), (x + step - 6, y + step - 6), color, -1)
                    cv2.rectangle(img, (x + 4, y + 4), (x + step - 10, y + step - 10), (250, 250, 250), 1)

        return img

    @classmethod
    def generate_source_suite(cls, output_dir: Path, num_sources: int = 30, seed: int = 42) -> List[Path]:
        """
        Generates a diverse suite of clean base images saved to output_dir.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        created_paths = []
        generators = [
            cls.generate_circuit_pattern,
            cls.generate_landscape_pattern,
            cls.generate_document_text_pattern,
            cls.generate_geometric_architecture_pattern,
        ]

        for i in range(num_sources):
            gen_func = generators[i % len(generators)]
            img_seed = seed + i * 17
            img = gen_func(size=(512, 512), seed=img_seed)
            
            filename = f"base_source_{i+1:03d}.png"
            file_path = output_dir / filename
            cv2.imwrite(str(file_path), img)
            created_paths.append(file_path)

        return created_paths
