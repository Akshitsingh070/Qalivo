"""
AI Inference Engine
Manages model loading and generation of handwritten lines from text.
Provides a clear, documented fallback to the font engine when a custom trained
checkpoint is not yet available.
"""
import os
import io
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class ModelNotTrainedError(Exception):
    """Raised when custom AI model inference is invoked without a trained checkpoint."""
    pass


class AIInferenceEngine:
    """
    Inference interface for the Qalivo Custom Handwriting AI Model.
    Transparently checks checkpoint directory and raises ModelNotTrainedError
    if no trained checkpoint is present, triggering font engine fallback.
    """

    def __init__(self, checkpoint_dir: str = "ai-model/checkpoints"):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.model = None
        self.device = None
        self.is_loaded = False

    def is_checkpoint_available(self) -> bool:
        if not self.checkpoint_dir.exists():
            return False
        checkpoints = list(self.checkpoint_dir.glob("*.pt"))
        return len(checkpoints) > 0

    def load_model(self, checkpoint_path: Optional[str] = None) -> bool:
        if not TORCH_AVAILABLE:
            logger.info("PyTorch not installed; AI inference engine will use font fallback.")
            return False

        if not self.is_checkpoint_available():
            logger.info(
                "No custom AI handwriting checkpoint found. "
                "The platform will use the font-based handwriting engine."
            )
            return False

        try:
            from ..models.generator import HandwritingGenerator
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            if not checkpoint_path:
                checkpoints = sorted(self.checkpoint_dir.glob("*.pt"))
                checkpoint_path = str(checkpoints[-1])

            ckpt = torch.load(checkpoint_path, map_location=self.device)
            self.model = HandwritingGenerator().to(self.device)
            self.model.load_state_dict(ckpt["generator"])
            self.model.eval()
            self.is_loaded = True
            logger.info(f"AI handwriting model successfully loaded from {checkpoint_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load AI model checkpoint: {e}")
            return False

    def generate_handwriting_line(self, text: str, style_name: str = "neat") -> bytes:
        """
        Generates a line image for given text.
        Raises ModelNotTrainedError if model is not trained yet.
        """
        if not self.is_loaded or self.model is None:
            raise ModelNotTrainedError(
                "Custom AI handwriting model is not trained yet. "
                "Use the font engine for instant generation."
            )

        # Tokenize text
        tokens = [ord(c) % 128 for c in text[:100]]
        tokens = tokens + [0] * (100 - len(tokens))

        text_tensor = torch.tensor([tokens], dtype=torch.long).to(self.device)
        noise = torch.randn(1, 128).to(self.device)
        dummy_style = torch.zeros(1, 1, 64, 256).to(self.device)

        with torch.no_grad():
            img_tensor = self.model(text_tensor, dummy_style, noise)
            from PIL import Image
            img_arr = ((img_tensor[0, 0].cpu().numpy() + 1.0) * 127.5).astype("uint8")
            pil_img = Image.fromarray(img_arr, mode="L")
            buf = io.BytesIO()
            pil_img.save(buf, format="PNG")
            return buf.getvalue()


ai_inference_engine = AIInferenceEngine()
