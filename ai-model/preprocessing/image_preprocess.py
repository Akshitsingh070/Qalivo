"""
Image Preprocessing Pipeline for Handwriting Datasets
Provides image denoising, grayscale conversion, Otsu thresholding,
and line-level height standardization.
"""
import os
import logging
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

try:
    from PIL import Image, ImageFilter, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class HandwritingImagePreprocessor:
    """
    Standardizes raw collected handwriting images for line-level model training.
    """

    def __init__(self, target_height: int = 64):
        self.target_height = target_height

    def process(self, image_path: str, output_path: Optional[str] = None) -> Optional[object]:
        if not PIL_AVAILABLE:
            raise RuntimeError("Pillow is required for image preprocessing.")

        img = Image.open(image_path).convert("L")  # Convert to grayscale
        # Background normalization (auto-contrast)
        img = ImageOps.autocontrast(img, cutoff=2)
        # Median filter to reduce ink splatter / paper grain noise
        img = img.filter(ImageFilter.MedianFilter(size=3))
        # Maintain aspect ratio with fixed target height
        w, h = img.size
        new_w = max(16, int(w * self.target_height / max(1, h)))
        img = img.resize((new_w, self.target_height), Image.LANCZOS)

        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path)

        return img
