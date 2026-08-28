import io
import re
import uuid
import logging
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image
from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.upload import ImageMetadata

logger = logging.getLogger("visionguard.services.validator")

# Magic byte signatures
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
RIFF_MAGIC = b"RIFF"
WEBP_MAGIC = b"WEBP"


class ImageValidatorService:
    """
    Service responsible for validating uploaded image integrity, verifying magic bytes,
    preventing malicious payloads, extracting image metadata, and safely persisting files.
    """

    @classmethod
    def get_upload_directory(cls) -> Path:
        """Returns the absolute Path for storing uploads."""
        settings = get_settings()
        backend_dir = Path(__file__).resolve().parent.parent.parent
        upload_dir = (backend_dir / settings.UPLOAD_DIR).resolve()
        upload_dir.mkdir(parents=True, exist_ok=True)
        return upload_dir

    @classmethod
    def sanitize_filename(cls, filename: str) -> str:
        """Removes dangerous path traversal and non-standard characters."""
        # Strip directory separators
        clean_name = Path(filename).name
        # Keep only alphanumeric, hyphens, underscores, and dots
        clean_name = re.sub(r"[^\w\.-]", "_", clean_name)
        return clean_name or "uploaded_image"

    @classmethod
    def verify_magic_bytes(cls, content: bytes) -> str:
        """
        Inspects the leading bytes of the raw payload to ensure true image signature.
        Returns the detected format string: 'JPEG', 'PNG', or 'WEBP'.
        """
        if content.startswith(JPEG_MAGIC):
            return "JPEG"
        if content.startswith(PNG_MAGIC):
            return "PNG"
        if content.startswith(RIFF_MAGIC) and len(content) >= 12 and content[8:12] == WEBP_MAGIC:
            return "WEBP"
        
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported or invalid file signature. Only genuine JPEG, PNG, and WEBP images are accepted."
        )

    @classmethod
    async def validate_and_store(cls, file: UploadFile) -> Tuple[ImageMetadata, str, str, Path]:
        """
        Performs full multi-stage validation:
        1. File existence and non-empty check
        2. Size limit enforcement
        3. Magic bytes / header inspection
        4. Deep PIL / OpenCV image decoding and corruption detection
        5. Secure persistent storage

        Returns: (metadata, original_filename, stored_filename, full_file_path)
        """
        settings = get_settings()
        original_filename = file.filename or "unknown_image"
        
        # 1. Read file bytes safely with size check
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        content = await file.read()
        
        file_size = len(content)
        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty (0 bytes). Please upload a valid image."
            )

        if file_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size ({file_size / (1024*1024):.2f}MB) exceeds maximum permitted limit of {settings.MAX_UPLOAD_SIZE_MB}MB."
            )

        # 2. Magic byte / signature check
        detected_format = cls.verify_magic_bytes(content)

        # 3. Deep image integrity verification via Pillow
        try:
            image_stream = io.BytesIO(content)
            with Image.open(image_stream) as pil_img:
                pil_img.verify()  # Validates headers, blocks, and CRC checksums
        except Exception as exc:
            logger.warning(f"Image integrity verification failed for '{original_filename}': {exc}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image file is corrupted, truncated, or unreadable by image parser."
            ) from exc

        # 4. Re-open to read physical dimensions and color modes
        try:
            image_stream.seek(0)
            with Image.open(image_stream) as pil_img:
                width, height = pil_img.size
                color_mode = pil_img.mode
                actual_format = pil_img.format or detected_format
                
                # Derive channel count
                if color_mode in ("RGBA", "CMYK"):
                    channels = 4
                elif color_mode in ("RGB", "YCbCr", "LAB", "HSV"):
                    channels = 3
                elif color_mode in ("L", "1", "P"):
                    channels = 1
                else:
                    channels = 3
        except Exception as exc:
            logger.error(f"Failed to read image properties for '{original_filename}': {exc}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to read image dimensions. The image file structure may be damaged."
            ) from exc

        # 5. OpenCV decodability check
        try:
            np_arr = np.frombuffer(content, np.uint8)
            cv_img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
            if cv_img is None:
                raise ValueError("OpenCV imdecode returned None")
        except Exception as exc:
            logger.warning(f"OpenCV decoding failed for '{original_filename}': {exc}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image failed computer vision decoding. Image may contain corrupted pixel buffers."
            ) from exc

        if width <= 0 or height <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image dimensions: width and height must be positive non-zero integers."
            )

        aspect_ratio = round(width / float(height), 4)

        metadata = ImageMetadata(
            width=width,
            height=height,
            format=actual_format.upper(),
            file_size=file_size,
            channels=channels,
            aspect_ratio=aspect_ratio,
            color_mode=color_mode,
        )

        # 6. Secure Storage
        clean_name = cls.sanitize_filename(original_filename)
        file_uuid = uuid.uuid4().hex
        stored_filename = f"{file_uuid}_{clean_name}"
        
        upload_dir = cls.get_upload_directory()
        destination_path = upload_dir / stored_filename
        
        try:
            with open(destination_path, "wb") as f:
                f.write(content)
            logger.info(f"Successfully validated and stored '{original_filename}' as '{stored_filename}' ({file_size} bytes, {width}x{height})")
        except Exception as exc:
            logger.error(f"Failed to write uploaded file to disk: {exc}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error while persisting uploaded file."
            ) from exc

        return metadata, original_filename, stored_filename, destination_path
