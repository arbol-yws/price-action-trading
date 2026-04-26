import pytest
import baostock as bs
from src.data.provider import get_all_stocks, get_kline


@pytest.mark.slow
class TestBaostockIntegration:
    @classmethod
    def setup_class(cls):
        bs.login()

    @classmethod
    def teardown_class(cls):
        bs.logout()

    def test_get_all_stocks_returns_data(self):
        # 找一个最近的交易日，例如 2025-01-24 (周五)
        # 注意：如果日期太近且未收盘，可能没数据
        stocks = get_all_stocks("2025-01-24")
        assert len(stocks) > 1000  # A股至少上千只
        assert all("code" in s for s in stocks)

    def test_get_kline_returns_valid_data(self):
        df = get_kline("sh.600000", "2025-01-01", "2025-01-24")
        assert len(df) > 0
        assert "open" in df.columns
        assert df.iloc[0]["open"] > 0
