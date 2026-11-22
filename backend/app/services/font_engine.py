"""
Font-Based Handwriting Engine
Renders text as realistic handwriting using handwriting TTF fonts.
Applies controlled variations (baseline jitter, slight angle variation, ink density)
and notebook composition (ruled lines, red margin, A4 format).
"""
import os
import io
import math
import random
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("Pillow not available.")

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas as rl_canvas
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("ReportLab not available.")

# Ink RGB color definitions
INK_COLORS: Dict[str, Tuple[int, int, int]] = {
    "blue": (24, 60, 150),
    "black": (28, 30, 36),
    "red": (160, 24, 24),
}

# Style to preferred TTF font names
STYLE_FONTS: Dict[str, str] = {
    "neat": "Kalam-Regular.ttf",
    "casual": "Caveat-Regular.ttf",
    "cursive": "DancingScript-Regular.ttf",
    "rounded": "PatrickHand-Regular.ttf",
    "slanted": "Kalam-Regular.ttf",
}

FONTS_DIR = Path(__file__).resolve().parent.parent.parent / "fonts"


class FontHandwritingEngine:
    """
    Renders text to authentic notebook pages using licensed handwriting fonts.
    Applies natural character/word spacing, slight baseline fluctuations,
    margin lines, ruled paper lines, and high-resolution output.
    """

    PAGE_WIDTH_PT, PAGE_HEIGHT_PT = 595.28, 841.89  # Standard A4 in points
    DPI = 150  # Default 150 DPI for balanced speed & crispness; print option can scale

    def __init__(self):
        self.font_cache: Dict[str, Any] = {}

    def _pt_to_px(self, points: float, dpi: int) -> int:
        return int(points * dpi / 72.0)

    def _resolve_font_path(self, style: str) -> Optional[str]:
        """Locate handwriting font file or search local system fonts."""
        target_name = STYLE_FONTS.get(style, "Kalam-Regular.ttf")
        local_path = FONTS_DIR / target_name
        if local_path.exists():
            return str(local_path)

        # Check any .ttf in FONTS_DIR
        if FONTS_DIR.exists():
            ttf_files = list(FONTS_DIR.glob("*.ttf"))
            if ttf_files:
                return str(ttf_files[0])

        # Check common Windows font paths for handwriting-like fonts
        windows_font_dirs = [Path("C:/Windows/Fonts")]
        candidates = ["segoesc.ttf", "comic.ttf", "Inkfree.ttf", "arial.ttf"]
        for wdir in windows_font_dirs:
            if wdir.exists():
                for cand in candidates:
                    p = wdir / cand
                    if p.exists():
                        return str(p)

        return None

    def _get_font(self, style: str, size_px: int, is_bold: bool = False):
        cache_key = f"{style}_{size_px}_{is_bold}"
        if cache_key in self.font_cache:
            return self.font_cache[cache_key]

        font_path = self._resolve_font_path(style)
        font = None
        if font_path and PIL_AVAILABLE:
            try:
                font = ImageFont.truetype(font_path, size=size_px)
            except Exception as e:
                logger.warning(f"Error loading TTF font {font_path}: {e}")

        if font is None and PIL_AVAILABLE:
            try:
                font = ImageFont.load_default()
            except Exception:
                font = None

        self.font_cache[cache_key] = font
        return font

    def render_notebook_page(
        self,
        elements: List[Dict[str, Any]],
        settings: Dict[str, Any],
        page_num: int = 1,
        dpi: Optional[int] = None,
    ) -> bytes:
        """
        Renders a single notebook page as PNG image bytes.
        """
        if not PIL_AVAILABLE:
            raise RuntimeError("Pillow is required for rendering notebook pages.")

        active_dpi = dpi or self.DPI
        w_px = self._pt_to_px(self.PAGE_WIDTH_PT, active_dpi)
        h_px = self._pt_to_px(self.PAGE_HEIGHT_PT, active_dpi)

        paper_style = settings.get("paper", "ruled")
        ink_name = settings.get("inkColor", "blue")
        base_ink = INK_COLORS.get(ink_name, INK_COLORS["blue"])
        style_name = settings.get("style", "neat")
        font_size_pt = settings.get("fontSize", 18)
        line_spacing_mult = settings.get("lineSpacing", 1.8)
        slant_deg = settings.get("writingSlant", -5.0)

        # 1. Create notebook paper canvas
        img = self._create_paper_canvas(w_px, h_px, paper_style, active_dpi)
        draw = ImageDraw.Draw(img)

        # Font & layout setup
        font_size_px = max(12, self._pt_to_px(font_size_pt, active_dpi))
        font = self._get_font(style_name, font_size_px)
        font_heading = self._get_font(style_name, int(font_size_px * 1.25), is_bold=True)

        margin_left_px = self._pt_to_px(settings.get("marginLeft", 80), active_dpi)
        margin_top_px = self._pt_to_px(settings.get("marginTop", 60), active_dpi)
        margin_right_px = w_px - self._pt_to_px(40, active_dpi)
        line_height_px = int(font_size_px * line_spacing_mult)

        curr_x = margin_left_px
        curr_y = margin_top_px

        for el in elements:
            el_type = el.get("type", "paragraph")
            text = el.get("text", "").strip()
            if not text:
                curr_y += line_height_px // 2
                continue

            current_font = font_heading if el_type == "heading" else font
            is_bullet = (el_type == "bullet")

            if el_type == "heading":
                curr_y += line_height_px // 3

            # Wrap text into lines
            wrapped_lines = self._wrap_text(text, current_font, margin_right_px - curr_x)

            for line_idx, line in enumerate(wrapped_lines):
                # If page limit exceeded, stop rendering to this page
                if curr_y + line_height_px > (h_px - self._pt_to_px(40, active_dpi)):
                    break

                line_x = curr_x
                if is_bullet and line_idx > 0:
                    line_x += self._pt_to_px(15, active_dpi)

                # Render line word-by-word with natural baseline and spacing variations
                self._render_line_with_variations(
                    draw=draw,
                    text=line,
                    font=current_font,
                    start_x=line_x,
                    baseline_y=curr_y,
                    base_color=base_ink,
                    slant=slant_deg,
                    active_dpi=active_dpi,
                )

                curr_y += line_height_px

            if el_type == "heading":
                curr_y += line_height_px // 4
            else:
                curr_y += line_height_px // 4

        # Page numbering in handwriting style at the bottom
        page_font = self._get_font(style_name, max(12, int(font_size_px * 0.75)))
        page_str = str(page_num)
        footer_y = h_px - self._pt_to_px(35, active_dpi)
        footer_x = w_px // 2
        draw.text((footer_x, footer_y), page_str, fill=(*base_ink, 170), font=page_font)

        out_buffer = io.BytesIO()
        img.save(out_buffer, format="PNG", optimize=True)
        return out_buffer.getvalue()

    def _create_paper_canvas(self, w: int, h: int, paper_style: str, dpi: int) -> Image.Image:
        """Construct realistic notebook background with margin and lines."""
        # Warm notebook paper color (slightly off-white cream)
        paper_color = (254, 253, 247)
        img = Image.new("RGB", (w, h), paper_color)
        draw = ImageDraw.Draw(img)

        # Subtle paper texture grain (slight noise)
        # Ruled notebook paper lines
        line_spacing_px = self._pt_to_px(25.0, dpi)  # standard ~8.8mm ruling
        start_y = self._pt_to_px(60, dpi)

        if paper_style == "ruled":
            # Draw faint blue horizontal lines
            rule_color = (205, 222, 245)
            y = start_y
            while y < (h - self._pt_to_px(30, dpi)):
                draw.line([(0, y), (w, y)], fill=rule_color, width=1)
                y += line_spacing_px

            # Draw vertical red margin line
            margin_x = self._pt_to_px(65, dpi)
            margin_color = (245, 170, 170)
            draw.line([(margin_x, 0), (margin_x, h)], fill=margin_color, width=2)

        elif paper_style == "grid":
            # Draw subtle grid lines
            grid_px = self._pt_to_px(16.0, dpi)
            grid_color = (220, 232, 248)
            for x in range(0, w, grid_px):
                draw.line([(x, 0), (x, h)], fill=grid_color, width=1)
            for y in range(0, h, grid_px):
                draw.line([(0, y), (w, y)], fill=grid_color, width=1)

            # Red margin line on grid paper too
            margin_x = self._pt_to_px(65, dpi)
            draw.line([(margin_x, 0), (margin_x, h)], fill=(245, 170, 170), width=2)

        # Plain paper keeps subtle cream tone
        return img

    def _wrap_text(self, text: str, font, max_width_px: int) -> List[str]:
        words = text.split()
        if not words:
            return []

        lines = []
        current_line = []

        for word in words:
            test_line = " ".join(current_line + [word])
            w = self._get_text_width(test_line, font)
            if w <= max_width_px:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    # Single word exceeds max width, keep it
                    lines.append(word)
                    current_line = []

        if current_line:
            lines.append(" ".join(current_line))

        return lines

    def _get_text_width(self, text: str, font) -> int:
        if font is None:
            return len(text) * 8
        try:
            bbox = font.getbbox(text)
            return bbox[2] - bbox[0]
        except Exception:
            return len(text) * 9

    def _render_line_with_variations(
        self,
        draw: ImageDraw.Draw,
        text: str,
        font,
        start_x: int,
        baseline_y: int,
        base_color: Tuple[int, int, int],
        slant: float,
        active_dpi: int,
    ):
        """
        Renders a line of text applying subtle natural human variations:
        - Baseline jitter (±1 to ±2 pixels)
        - Slight per-word spacing variation
        - Subtle ink pressure/color variations
        """
        words = text.split(" ")
        cursor_x = start_x
        space_width = self._get_text_width(" ", font)

        for i, word in enumerate(words):
            # Human jitter: slight baseline drift per word
            jitter_y = random.uniform(-1.5, 1.5)
            # Subtle ink variation (simulating pressure changes)
            tint_delta = random.randint(-12, 12)
            actual_color = tuple(max(0, min(255, c + tint_delta)) for c in base_color)

            draw.text(
                (cursor_x, baseline_y + jitter_y),
                word,
                fill=actual_color,
                font=font,
            )

            word_w = self._get_text_width(word, font)
            # Natural space variation (human spacing is not perfectly uniform)
            human_space = space_width * random.uniform(0.92, 1.08)
            cursor_x += int(word_w + human_space)

    def render_document_to_pdf(
        self,
        pages_elements: List[List[Dict[str, Any]]],
        settings: Dict[str, Any],
        output_path: str,
    ) -> bool:
        """
        Takes structured elements per page, renders each as notebook image,
        and saves as a multi-page PDF via ReportLab.
        """
        if not REPORTLAB_AVAILABLE:
            logger.error("ReportLab not available.")
            return False

        page_images_bytes: List[bytes] = []

        for p_idx, elements in enumerate(pages_elements, 1):
            png_bytes = self.render_notebook_page(elements, settings, page_num=p_idx)
            page_images_bytes.append(png_bytes)

        # Compile images into PDF
        from .notebook_renderer import notebook_renderer
        return notebook_renderer.render_to_pdf(page_images_bytes, output_path)


font_engine = FontHandwritingEngine()
