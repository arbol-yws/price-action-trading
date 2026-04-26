import logging
from datetime import datetime, timedelta

from typing import Iterator

import baostock as bs

from src.data.provider import get_all_stocks, get_kline
from src.patterns.pinbar import detect_pinbar
from src.patterns.engulfing import detect_engulfing

logger = logging.getLogger(__name__)


def scan(date: str = None, lookback_days: int = 30) -> Iterator[dict]:
    """扫描全市场，检测 Pinbar 和吞没形态。

    Args:
        date: 扫描日期 YYYY-MM-DD，默认今天
        lookback_days: 往前拉取K线天数

    Returns:
        命中信号的生成器
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    # 为了计算吞没形态，至少需要2根K线。
    # 稍微多拉一点数据以防万一。
    start_date = (datetime.strptime(date, "%Y-%m-%d") - timedelta(days=lookback_days + 15)).strftime("%Y-%m-%d")

    bs.login()
    try:
        stocks = get_all_stocks(date)
        logger.info(f"共获取 {len(stocks)} 只股票")

        for i, stock in enumerate(stocks):
            code = stock["code"]
            name = stock.get("code_name", "")

            if (i + 1) % 500 == 0:
                logger.info(f"进度: {i + 1}/{len(stocks)}")

            try:
                df = get_kline(code, start_date, date)
            except Exception as e:
                logger.warning(f"获取 {code} K线失败: {e}")
                continue

            if len(df) < 2:
                continue

            last = df.iloc[-1]
            prev = df.iloc[-2]

            # 计算振幅
            high = last["high"]
            low = last["low"]
            preclose = last["preclose"]
            amplitude = round((high - low) / preclose * 100, 2) if preclose > 0 else 0.0

            last_row = {"open": last["open"], "high": last["high"],
                        "low": last["low"], "close": last["close"]}
            prev_row = {"open": prev["open"], "high": prev["high"],
                        "low": prev["low"], "close": prev["close"]}

            # Pinbar 检测
            pinbar = detect_pinbar(last_row)
            if pinbar:
                body = abs(last["close"] - last["open"])
                total_range = last["high"] - last["low"]
                # 计算影线比例作为细节
                if pinbar == "bullish":
                    shadow = min(last["open"], last["close"]) - last["low"]
                else:
                    shadow = last["high"] - max(last["open"], last["close"])

                yield {
                    "date": last["date"],
                    "code": code,
                    "name": name,
                    "pattern": "看涨pinbar" if pinbar == "bullish" else "看跌pinbar",
                    "close": last["close"],
                    "volume": last["volume"],
                    "amplitude": amplitude,
                    "details": {
                        "body_ratio": round(body / total_range, 3) if total_range > 0 else 0,
                        "shadow_ratio": round(shadow / body, 2) if body > 0 else 0,
                    },
                }

            # 吞没检测
            engulfing = detect_engulfing(prev_row, last_row)
            if engulfing:
                yield {
                    "date": last["date"],
                    "code": code,
                    "name": name,
                    "pattern": "看涨吞没" if engulfing == "bullish" else "看跌吞没",
                    "close": last["close"],
                    "volume": last["volume"],
                    "amplitude": amplitude,
                    "details": {},
                }

        logger.info("扫描完成")
    finally:
        bs.logout()
