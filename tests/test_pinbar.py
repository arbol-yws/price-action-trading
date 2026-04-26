import pytest
from src.patterns.pinbar import detect_pinbar


class TestBullishPinbar:
    """看涨 Pinbar: 长下影线、小实体、收盘在上部"""

    def test_classic_bullish_pinbar(self):
        """经典看涨 Pinbar: 下影线是实体3倍"""
        row = {"open": 10.1, "high": 10.2, "low": 9.0, "close": 10.15}
        assert detect_pinbar(row) == "bullish"

    def test_bullish_pinbar_doji_style(self):
        """十字星型看涨 Pinbar: 开收盘几乎相同"""
        row = {"open": 10.0, "high": 10.05, "low": 9.0, "close": 10.0}
        assert detect_pinbar(row) == "bullish"

    def test_not_bullish_when_upper_shadow_too_long(self):
        """上影线太长，不算看涨 Pinbar"""
        row = {"open": 10.0, "high": 10.8, "low": 9.0, "close": 10.1}
        assert detect_pinbar(row) is None

    def test_not_bullish_when_body_too_large(self):
        """实体太大，不算 Pinbar"""
        row = {"open": 9.5, "high": 10.5, "low": 9.0, "close": 10.5}
        assert detect_pinbar(row) is None


class TestBearishPinbar:
    """看跌 Pinbar: 长上影线、小实体、收盘在下部"""

    def test_classic_bearish_pinbar(self):
        """经典看跌 Pinbar: 上影线是实体3倍"""
        row = {"open": 9.9, "high": 11.0, "low": 9.8, "close": 9.85}
        assert detect_pinbar(row) == "bearish"

    def test_bearish_pinbar_doji_style(self):
        """十字星型看跌 Pinbar"""
        row = {"open": 10.0, "high": 11.0, "low": 9.95, "close": 10.0}
        assert detect_pinbar(row) == "bearish"

    def test_not_bearish_when_lower_shadow_too_long(self):
        """下影线太长，不算看跌 Pinbar"""
        row = {"open": 10.0, "high": 11.0, "low": 9.2, "close": 9.9}
        assert detect_pinbar(row) is None


class TestEdgeCases:
    """边界情况"""

    def test_flat_candle_returns_none(self):
        """开高低收全相同（一字板），返回 None"""
        row = {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0}
        assert detect_pinbar(row) is None

    def test_normal_candle_returns_none(self):
        """普通K线，无明显影线"""
        row = {"open": 10.0, "high": 10.5, "low": 9.8, "close": 10.3}
        assert detect_pinbar(row) is None
