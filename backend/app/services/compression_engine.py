"""
PDF Compression Engine
Provides three compression levels:
- high_quality: Crisp 200 DPI, 90% JPEG quality, minimal compression
- balanced: Clean 150 DPI, 75% JPEG quality, standard file size
- small: Compact 100 DPI, 55% JPEG quality, maximum reduction for sharing/email
"""
import os
import io
import shutil
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


COMPRESSION_MODES: Dict[str, Dict[str, Any]] = {
    "high_quality": {"dpi": 200, "quality": 90, "format": "JPEG"},
    "balanced":     {"dpi": 150, "quality": 75, "format": "JPEG"},
    "small":        {"dpi": 100, "quality": 55, "format": "JPEG"},
}


class CompressionEngine:
    """
    Compresses handwritten notebook PDFs through image resampling,
    JPEG re-encoding, and PDF object stream optimization.
    """

    def compress(
        self,
        input_path: str,
        output_path: str,
        mode: str = "balanced",
    ) -> Dict[str, Any]:
        """
        Compresses a generated handwriting PDF according to the chosen mode.
        Returns compression statistics: original_size, compressed_size, compression_percent.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input PDF not found: {input_path}")

        original_size = os.path.getsize(input_path)
        config = COMPRESSION_MODES.get(mode, COMPRESSION_MODES["balanced"])

        # If PyMuPDF is not installed, fallback to copying
        if not PYMUPDF_AVAILABLE:
            logger.warning("PyMuPDF not available; copying file without recompression.")
            shutil.copy2(input_path, output_path)
            compressed_size = os.path.getsize(output_path)
            return self._calculate_stats(original_size, compressed_size)

        try:
            src_doc = fitz.open(input_path)
            out_doc = fitz.open()

            for page in src_doc:
                # Calculate scale based on target DPI
                target_dpi = config["dpi"]
                scale = target_dpi / 72.0
                matrix = fitz.Matrix(scale, scale)
                pix = page.get_pixmap(matrix=matrix)

                if PIL_AVAILABLE:
                    img_bytes = pix.tobytes("png")
                    pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                    jpeg_buf = io.BytesIO()
                    pil_img.save(
                        jpeg_buf,
                        format="JPEG",
                        quality=config["quality"],
                        optimize=True,
                    )
                    jpeg_data = jpeg_buf.getvalue()

                    new_page = out_doc.new_page(
                        width=page.rect.width,
                        height=page.rect.height,
                    )
                    new_page.insert_image(new_page.rect, stream=jpeg_data)
                else:
                    new_page = out_doc.new_page(
                        width=page.rect.width,
                        height=page.rect.height,
                    )
                    new_page.insert_image(new_page.rect, pixmap=pix)

            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            out_doc.save(
                output_path,
                garbage=4,
                deflate=True,
                clean=True,
            )
            src_doc.close()
            out_doc.close()

            compressed_size = os.path.getsize(output_path)
            return self._calculate_stats(original_size, compressed_size)

        except Exception as e:
            logger.error(f"Error compressing PDF: {e}", exc_info=True)
            # Safe fallback: copy original
            shutil.copy2(input_path, output_path)
            compressed_size = os.path.getsize(output_path)
            return self._calculate_stats(original_size, compressed_size)

    def _calculate_stats(self, original: int, compressed: int) -> Dict[str, Any]:
        percent = 0.0
        if original > 0:
            percent = round(max(0.0, (original - compressed) / original * 100.0), 1)
        return {
            "original_size": original,
            "compressed_size": compressed,
            "compression_percent": percent,
        }


compression_engine = CompressionEngine()
