import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from src.data.provider import get_all_stocks, get_kline


class TestGetAllStocks:
    @patch("src.data.provider.bs")
    def test_filters_to_a_shares_only(self, mock_bs):
        """只保留 sh.6x / sz.0x / sz.3x 开头的股票"""
        mock_rs = MagicMock()
        mock_rs.error_code = "0"
        rows = [
            ["sh.600000", "1", "浦发银行"],
            ["sz.000001", "1", "平安银行"],
            ["sz.300001", "1", "特锐德"],
            ["sh.000001", "1", "上证指数"],     # 指数，应过滤
            ["sz.399001", "1", "深证成指"],     # 指数，应过滤
            ["sh.600999", "1", "ST招商"],       # ST，应过滤
        ]
        call_count = [0]

        def mock_next():
            if call_count[0] < len(rows):
                call_count[0] += 1
                return True
            return False

        def mock_get_row():
            return rows[call_count[0] - 1]

        mock_rs.next = mock_next
        mock_rs.get_row_data = mock_get_row
        mock_rs.fields = ["code", "tradeStatus", "code_name"]
        mock_bs.query_all_stock.return_value = mock_rs

        result = get_all_stocks("2026-04-25")
        # sh.000001(指数)和sz.399001(指数)应被过滤，ST也被过滤
        codes = [r["code"] for r in result]
        assert "sh.600000" in codes
        assert "sz.000001" in codes
        assert "sz.300001" in codes
        assert "sh.000001" not in codes
        assert "sz.399001" not in codes
        assert "sh.600999" not in codes


class TestGetKline:
    @patch("src.data.provider.bs")
    def test_returns_dataframe_with_float_columns(self, mock_bs):
        mock_rs = MagicMock()
        mock_rs.error_code = "0"
        mock_rs.fields = ["date", "code", "open", "high", "low", "close", "preclose", "volume"]
        rows = [
            ["2026-04-25", "sh.600000", "10.0", "10.5", "9.8", "10.3", "9.9", "1000000"],
        ]
        call_count = [0]

        def mock_next():
            if call_count[0] < len(rows):
                call_count[0] += 1
                return True
            return False

        mock_rs.next = mock_next
        mock_rs.get_row_data = lambda: rows[call_count[0] - 1]
        mock_bs.query_history_k_data_plus.return_value = mock_rs

        df = get_kline("sh.600000", "2026-04-01", "2026-04-25")
        assert len(df) == 1
        assert df.iloc[0]["open"] == 10.0
        assert isinstance(df.iloc[0]["open"], float)
        assert "preclose" in df.columns
        assert df.iloc[0]["preclose"] == 9.9
        assert isinstance(df.iloc[0]["preclose"], float)
