"""
Notebook Page Renderer Service
Composes rendered notebook page images into standard A4 PDF files using ReportLab.
"""
import io
import os
import logging
from typing import List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.lib.utils import ImageReader
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("ReportLab not available.")


class NotebookRenderer:
    """
    Composes high-resolution rendered handwriting notebook page images
    into a standardized, downloadable A4 PDF.
    """

    PAGE_WIDTH_PT, PAGE_HEIGHT_PT = 595.28, 841.89  # A4

    def render_to_pdf(
        self,
        page_images: List[bytes],  # List of PNG/JPEG byte streams
        output_path: str,
        title: str = "Handwritten Notes - Qalivo",
        author: str = "Qalivo Handwriting Platform",
    ) -> bool:
        """
        Embeds rendered notebook page images into an A4 PDF document.
        """
        if not REPORTLAB_AVAILABLE:
            logger.error("ReportLab is not installed.")
            return False

        if not page_images:
            logger.warning("No page images provided to render_to_pdf.")
            return False

        try:
            # Ensure parent output directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            pdf_canvas = rl_canvas.Canvas(output_path, pagesize=A4)
            pdf_canvas.setTitle(title)
            pdf_canvas.setAuthor(author)
            pdf_canvas.setCreator("Qalivo AI Handwriting Engine")

            for img_bytes in page_images:
                buf = io.BytesIO(img_bytes)
                reader = ImageReader(buf)
                pdf_canvas.drawImage(
                    reader,
                    0,
                    0,
                    width=self.PAGE_WIDTH_PT,
                    height=self.PAGE_HEIGHT_PT,
                    preserveAspectRatio=False,
                )
                pdf_canvas.showPage()

            pdf_canvas.save()
            return True
        except Exception as e:
            logger.error(f"Failed to generate notebook PDF: {e}", exc_info=True)
            return False


notebook_renderer = NotebookRenderer()
