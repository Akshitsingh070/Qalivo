import pytest
from app.services.compression_engine import CompressionEngine


def test_stats_calculation():
    engine = CompressionEngine()
    stats = engine._calculate_stats(100000, 40000)
    assert stats["original_size"] == 100000
    assert stats["compressed_size"] == 40000
    assert stats["compression_percent"] == 60.0


def test_zero_original_size():
    engine = CompressionEngine()
    stats = engine._calculate_stats(0, 0)
    assert stats["compression_percent"] == 0.0
