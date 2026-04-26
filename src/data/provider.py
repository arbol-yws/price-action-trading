import re
import baostock as bs
import pandas as pd


# A股代码正则：sh.60xxxx 或 sz.00xxxx 或 sz.30xxxx
_A_SHARE_PATTERN = re.compile(r"^(sh\.60|sz\.00|sz\.30)\d{4}$")


def get_all_stocks(date: str) -> list[dict]:
    """获取指定日期全部A股列表（过滤指数、基金、ST）。

    Args:
        date: 日期，格式 YYYY-MM-DD

    Returns:
        [{"code": "sh.600000", "code_name": "浦发银行"}, ...]
    """
    rs = bs.query_all_stock(day=date)
    results = []
    while (rs.error_code == "0") and rs.next():
        row = rs.get_row_data()
        code = row[0]
        trade_status = row[1]
        name = row[2] if len(row) > 2 else ""

        # 过滤非A股代码
        if not _A_SHARE_PATTERN.match(code):
            continue
        # 过滤停牌
        if trade_status != "1":
            continue
        # 过滤ST
        if "ST" in name.upper():
            continue

        results.append({"code": code, "code_name": name})
    return results


def get_kline(code: str, start_date: str, end_date: str) -> pd.DataFrame:
    """获取单只股票的日K线数据。

    Args:
        code: 股票代码，如 sh.600000
        start_date: 开始日期 YYYY-MM-DD
        end_date: 结束日期 YYYY-MM-DD

    Returns:
        DataFrame with columns: date, code, open, high, low, close, volume
    """
    rs = bs.query_history_k_data_plus(
        code=code,
        fields="date,code,open,high,low,close,preclose,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="2",  # 前复权
    )
    data_list = []
    while (rs.error_code == "0") and rs.next():
        data_list.append(rs.get_row_data())

    if not data_list:
        return pd.DataFrame(columns=["date", "code", "open", "high", "low", "close", "preclose", "volume"])

    df = pd.DataFrame(data_list, columns=rs.fields)
    for col in ["open", "high", "low", "close", "preclose", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df
