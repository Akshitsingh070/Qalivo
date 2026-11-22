import os
import io
import pytest
from app.services.font_engine import FontHandwritingEngine


def test_font_engine_instantiation():
    engine = FontHandwritingEngine()
    assert engine is not None
    assert engine.DPI == 150


def test_notebook_canvas_creation():
    engine = FontHandwritingEngine()
    canvas = engine._create_paper_canvas(w=600, h=800, paper_style="ruled", dpi=72)
    assert canvas.size == (600, 800)


def test_render_notebook_page():
    engine = FontHandwritingEngine()
    elements = [
        {"type": "heading", "text": "Lecture 1: Computer Vision"},
        {"type": "paragraph", "text": "Convolutional networks process visual features hierarchically."},
        {"type": "bullet", "text": "• Feature extraction"},
        {"type": "bullet", "text": "• Max pooling"},
    ]
    settings = {
        "style": "neat",
        "inkColor": "blue",
        "paper": "ruled",
        "fontSize": 16,
        "lineSpacing": 1.8,
        "writingSlant": -4.0,
    }
    png_bytes = engine.render_notebook_page(elements, settings, page_num=1)
    assert png_bytes is not None
    assert len(png_bytes) > 1000
    assert png_bytes.startswith(b"\x89PNG")
