"""
Data Augmentation for Handwriting Synthesis Training
Applies realistic physical writing variations:
subtle slant rotation, mild ink bleed, noise, and pressure modulation.
"""
import random
from typing import Optional

try:
    from PIL import Image, ImageFilter, ImageEnhance
    import numpy as np
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class HandwritingAugmentor:
    """Applies controlled physical perturbations simulating human handwriting."""

    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)

    def augment(self, img):
        if not PIL_AVAILABLE:
            return img

        # 1. Subtle rotation (-3 to +3 degrees)
        angle = random.uniform(-3.0, 3.0)
        img = img.rotate(angle, resample=Image.BICUBIC, fillcolor=255, expand=False)

        # 2. Ink pressure / density variation
        brightness_factor = random.uniform(0.85, 1.15)
        img = ImageEnhance.Brightness(img).enhance(brightness_factor)

        # 3. Optional mild blur simulating ink bleed on porous notebook paper
        if random.random() < 0.3:
            img = img.filter(ImageFilter.GaussianBlur(radius=0.4))

        return img
