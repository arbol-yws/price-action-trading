from typing import Optional


def detect_engulfing(prev: dict, curr: dict) -> Optional[str]:
    """检测两根连续K线是否构成吞没形态。

    Args:
        prev: 前一根K线 (open, high, low, close)
        curr: 当前K线 (open, high, low, close)

    Returns:
        "bullish" / "bearish" / None
    """
    prev_body = abs(prev["close"] - prev["open"])
    curr_body = abs(curr["close"] - curr["open"])

    if prev_body == 0 or curr_body == 0:
        return None

    # 力度检查：当前实体 >= 前一根 * 1.2
    if curr_body < prev_body * 1.2:
        return None

    # 看涨吞没：前阴 + 当前阳 + 完全包住
    if (prev["close"] < prev["open"]
            and curr["close"] > curr["open"]
            and curr["close"] > prev["open"]
            and curr["open"] < prev["close"]):
        return "bullish"

    # 看跌吞没：前阳 + 当前阴 + 完全包住
    if (prev["close"] > prev["open"]
            and curr["close"] < curr["open"]
            and curr["close"] < prev["open"]
            and curr["open"] > prev["close"]):
        return "bearish"

    return None
