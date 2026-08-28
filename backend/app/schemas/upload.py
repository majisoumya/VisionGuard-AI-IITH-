from typing import Optional
from pydantic import BaseModel, Field


class ImageMetadata(BaseModel):
    """Extracted physical and encoding properties of the validated image."""
    width: int = Field(..., gt=0, description="Image width in pixels")
    height: int = Field(..., gt=0, description="Image height in pixels")
    format: str = Field(..., description="Detected image encoding format (JPEG, PNG, WEBP)")
    file_size: int = Field(..., gt=0, description="Exact file size in bytes")
    channels: int = Field(..., ge=1, le=4, description="Number of color channels (e.g. 1=Grayscale, 3=RGB, 4=RGBA)")
    aspect_ratio: float = Field(..., gt=0, description="Width to height ratio (W/H)")
    color_mode: str = Field(..., description="Pillow color mode (e.g. RGB, RGBA, L)")


class ValidationSuccessResponse(BaseModel):
    """Response returned when an uploaded image passes all security and integrity checks."""
    status: str = Field(default="validated", description="Current validation state")
    message: str = Field(default="Image successfully validated and stored for analysis")
    original_filename: str = Field(..., description="Original filename provided by client")
    stored_filename: str = Field(..., description="Secure, unique UUID-based filename on disk")
    metadata: ImageMetadata = Field(..., description="Extracted image dimensions and attributes")
