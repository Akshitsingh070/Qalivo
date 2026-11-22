import pytest
from app.services.pdf_processor import PDFProcessor


def test_structure_text_paragraphs():
    processor = PDFProcessor()
    raw = "First line of the chapter.\nStill in first paragraph.\n\nSecond paragraph starts here."
    elements = processor._structure_text(raw)
    types = [e["type"] for e in elements]
    assert "paragraph" in types
    assert len(elements) == 2


def test_structure_text_bullet_points():
    processor = PDFProcessor()
    raw = "Key points to remember:\n• Point one\n• Point two\n* Point three\n1. Numbered item"
    elements = processor._structure_text(raw)
    bullet_elements = [e for e in elements if e["type"] == "bullet"]
    assert len(bullet_elements) >= 3


def test_structure_text_heading_detection():
    processor = PDFProcessor()
    raw = "CHAPTER 1: INTRODUCTION TO NEURAL NETWORKS\nDeep learning is a subset of machine learning."
    elements = processor._structure_text(raw)
    assert elements[0]["type"] == "heading"
    assert elements[1]["type"] == "paragraph"
