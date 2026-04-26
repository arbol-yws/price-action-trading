import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from src.scanner import scan


class TestScanner:
    @patch("src.scanner.get_kline")
    @patch("src.scanner.get_all_stocks")
    @patch("src.scanner.bs")
    def test_detects_pinbar_in_scan(self, mock_bs, mock_stocks, mock_kline):
        mock_bs.login.return_value = MagicMock(error_code="0")
        mock_stocks.return_value = [{"code": "sh.600000", "code_name": "浦发银行"}]

        # 构造一个看涨 Pinbar K线
        # 需要至少两根K线以便 detect_engulfing 不会报错，虽然本测试关注 pinbar
        mock_kline.return_value = pd.DataFrame([
            {"date": "2026-04-24", "code": "sh.600000",
             "open": 10.0, "high": 10.2, "low": 10.0, "close": 10.1, "volume": 100, "preclose": 10.0},
            {"date": "2026-04-25", "code": "sh.600000",
             "open": 10.1, "high": 10.2, "low": 9.0, "close": 10.15, "volume": 200, "preclose": 10.1},
        ])

        results = list(scan(date="2026-04-25"))
        assert len(results) >= 1
        assert any(r["pattern"] == "看涨pinbar" for r in results)
        assert results[0]["code"] == "sh.600000"
        # amplitude = round((10.2 - 9.0) / 10.1 * 100, 2) = 11.88
        assert results[0]["amplitude"] == 11.88

    @patch("src.scanner.get_kline")
    @patch("src.scanner.get_all_stocks")
    @patch("src.scanner.bs")
    def test_detects_engulfing_in_scan(self, mock_bs, mock_stocks, mock_kline):
        mock_bs.login.return_value = MagicMock(error_code="0")
        mock_stocks.return_value = [{"code": "sz.000001", "code_name": "平安银行"}]

        # 构造看涨吞没
        mock_kline.return_value = pd.DataFrame([
            {"date": "2026-04-24", "code": "sz.000001",
             "open": 10.3, "high": 10.4, "low": 10.0, "close": 10.1, "volume": 100, "preclose": 10.3},
            {"date": "2026-04-25", "code": "sz.000001",
             "open": 10.0, "high": 10.6, "low": 9.9, "close": 10.5, "volume": 200, "preclose": 10.1},
        ])

        results = list(scan(date="2026-04-25"))
        assert any(r["pattern"] == "看涨吞没" for r in results)
        # amplitude = round((10.6 - 9.9) / 10.1 * 100, 2) = 6.93
        assert any(r["amplitude"] == 6.93 for r in results)

    @patch("src.scanner.get_kline")
    @patch("src.scanner.get_all_stocks")
    @patch("src.scanner.bs")
    def test_empty_kline_no_crash(self, mock_bs, mock_stocks, mock_kline):
        mock_bs.login.return_value = MagicMock(error_code="0")
        mock_stocks.return_value = [{"code": "sh.600000", "code_name": "浦发银行"}]
        mock_kline.return_value = pd.DataFrame(
            columns=["date", "code", "open", "high", "low", "close", "volume", "preclose"]
        )

        results = list(scan(date="2026-04-25"))
        assert results == []
