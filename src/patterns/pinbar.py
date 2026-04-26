from typing import Optional


def detect_pinbar(row: dict) -> Optional[str]:
    """检测单根K线是否为 Pinbar。

    Args:
        row: 包含 open, high, low, close 的字典

    Returns:
        "bullish" / "bearish" / None
    """
    o, h, l, c = row["open"], row["high"], row["low"], row["close"]
    body = abs(c - o)
    upper_shadow = h - max(o, c)
    lower_shadow = min(o, c) - l
    total_range = h - l

    if total_range == 0:
        return None

    body_ratio = body / total_range

    # 实体占比必须小
    if body_ratio >= 0.35:
        return None

    # 看涨 Pinbar: 长下影线 (Tail), 短上影线 (Nose), 收盘在上方
    if (lower_shadow >= body * 2.0
            and lower_shadow > total_range * 0.6
            and upper_shadow < total_range * 0.15
            and c > l + total_range * 0.5):
        return "bullish"

    # 看跌 Pinbar: 长上影线 (Tail), 短下影线 (Nose), 收盘在下方
    if (upper_shadow >= body * 2.0
            and upper_shadow > total_range * 0.6
            and lower_shadow < total_range * 0.15
            and c < h - total_range * 0.5):
        return "bearish"

    return None
