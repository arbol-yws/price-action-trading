import pytest
from src.patterns.engulfing import detect_engulfing


class TestBullishEngulfing:
    """看涨吞没: 阴线后接强势阳线，实体完全包住"""

    def test_classic_bullish_engulfing(self):
        prev = {"open": 10.3, "high": 10.4, "low": 10.0, "close": 10.1}
        curr = {"open": 10.0, "high": 10.6, "low": 9.9, "close": 10.5}
        assert detect_engulfing(prev, curr) == "bullish"

    def test_not_bullish_when_not_fully_engulfing(self):
        """当前实体未完全包住前一根"""
        prev = {"open": 10.3, "high": 10.4, "low": 10.0, "close": 10.1}
        curr = {"open": 10.15, "high": 10.35, "low": 10.1, "close": 10.25}
        assert detect_engulfing(prev, curr) is None

    def test_not_bullish_when_prev_is_bullish(self):
        """前一根是阳线，不算看涨吞没"""
        prev = {"open": 10.0, "high": 10.4, "low": 9.9, "close": 10.3}
        curr = {"open": 9.9, "high": 10.6, "low": 9.8, "close": 10.5}
        assert detect_engulfing(prev, curr) is None


class TestBearishEngulfing:
    """看跌吞没: 阳线后接强势阴线"""

    def test_classic_bearish_engulfing(self):
        prev = {"open": 10.0, "high": 10.3, "low": 9.9, "close": 10.2}
        curr = {"open": 10.3, "high": 10.4, "low": 9.7, "close": 9.8}
        assert detect_engulfing(prev, curr) == "bearish"

    def test_not_bearish_when_weak_engulfing(self):
        """吞没力度不足（< 1.2倍）"""
        prev = {"open": 10.0, "high": 10.2, "low": 9.9, "close": 10.15}
        # prev_body = 0.15, curr_body = 0.16 (1.06x)
        curr = {"open": 10.16, "high": 10.2, "low": 9.95, "close": 10.0}
        assert detect_engulfing(prev, curr) is None


class TestEdgeCases:
    def test_flat_candles(self):
        prev = {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0}
        curr = {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0}
        assert detect_engulfing(prev, curr) is None
