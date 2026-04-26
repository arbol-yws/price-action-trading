# Pinbar Scanner 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个全市场 A 股 Pinbar + 吞没形态日 K 线扫描工具，基于 baostock 数据源。

**Architecture:** 模块化设计，分为数据层（baostock 封装）、形态识别层（Pinbar/Engulfing 各一模块）、扫描调度器和 CLI 入口。各模块通过简单函数调用组合，无需框架。

**Tech Stack:** Python 3.10+, baostock, pandas, tabulate, pytest

---

## Task 1: 项目脚手架

**Files:**
- Create: `requirements.txt`
- Create: `src/__init__.py`
- Create: `src/data/__init__.py`
- Create: `src/patterns/__init__.py`
- Create: `.gitignore`

**Step 1: 创建 requirements.txt**

```
baostock
pandas
tabulate
pytest
```

**Step 2: 创建目录结构和 __init__.py**

```bash
mkdir -p src/data src/patterns tests output logs
touch src/__init__.py src/data/__init__.py src/patterns/__init__.py tests/__init__.py
```

**Step 3: 创建 .gitignore**

```
__pycache__/
*.pyc
.venv/
output/*.csv
logs/*.log
.idea/
```

**Step 4: 安装依赖**

Run: `pip install -r requirements.txt`
Expected: 所有依赖安装成功

**Step 5: Commit**

```bash
git add requirements.txt src/ tests/ .gitignore
git commit -m "chore: scaffold project structure"
```

---

## Task 2: Pinbar 检测 — 测试

**Files:**
- Create: `tests/test_pinbar.py`

**Step 1: 编写 Pinbar 检测测试**

```python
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
```

**Step 2: 运行测试确认失败**

Run: `pytest tests/test_pinbar.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'src.patterns.pinbar'`

---

## Task 3: Pinbar 检测 — 实现

**Files:**
- Create: `src/patterns/pinbar.py`

**Step 1: 实现 detect_pinbar**

```python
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

    # 看涨 Pinbar: 长下影线
    if (lower_shadow >= body * 2.0
            and upper_shadow < body * 1.0
            and c > l + total_range * 0.6):
        return "bullish"

    # 看跌 Pinbar: 长上影线
    if (upper_shadow >= body * 2.0
            and lower_shadow < body * 1.0
            and c < h - total_range * 0.6):
        return "bearish"

    return None
```

**Step 2: 运行测试确认通过**

Run: `pytest tests/test_pinbar.py -v`
Expected: 全部 PASS

**Step 3: Commit**

```bash
git add src/patterns/pinbar.py tests/test_pinbar.py
git commit -m "feat: add Pinbar detection with tests"
```

---

## Task 4: 吞没形态检测 — 测试

**Files:**
- Create: `tests/test_engulfing.py`

**Step 1: 编写吞没形态测试**

```python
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
        curr = {"open": 10.2, "high": 10.25, "low": 9.95, "close": 9.98}
        assert detect_engulfing(prev, curr) is None


class TestEdgeCases:
    def test_flat_candles(self):
        prev = {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0}
        curr = {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0}
        assert detect_engulfing(prev, curr) is None
```

**Step 2: 运行测试确认失败**

Run: `pytest tests/test_engulfing.py -v`
Expected: FAIL — `ModuleNotFoundError`

---

## Task 5: 吞没形态检测 — 实现

**Files:**
- Create: `src/patterns/engulfing.py`

**Step 1: 实现 detect_engulfing**

```python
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
```

**Step 2: 运行测试确认通过**

Run: `pytest tests/test_engulfing.py -v`
Expected: 全部 PASS

**Step 3: Commit**

```bash
git add src/patterns/engulfing.py tests/test_engulfing.py
git commit -m "feat: add Engulfing pattern detection with tests"
```

---

## Task 6: 数据获取层 — 测试

**Files:**
- Create: `tests/test_provider.py`

**Step 1: 编写数据层测试（mock baostock）**

注意：这些测试 mock baostock 以避免网络依赖。集成测试在 Task 9 中单独做。

```python
import pytest
from unittest.mock import patch, MagicMock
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


class TestGetKline:
    @patch("src.data.provider.bs")
    def test_returns_dataframe_with_float_columns(self, mock_bs):
        mock_rs = MagicMock()
        mock_rs.error_code = "0"
        mock_rs.fields = ["date", "code", "open", "high", "low", "close", "volume"]
        rows = [
            ["2026-04-25", "sh.600000", "10.0", "10.5", "9.8", "10.3", "1000000"],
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
```

**Step 2: 运行测试确认失败**

Run: `pytest tests/test_provider.py -v`
Expected: FAIL — `ModuleNotFoundError`

---

## Task 7: 数据获取层 — 实现

**Files:**
- Create: `src/data/provider.py`

**Step 1: 实现数据获取层**

```python
import re
import baostock as bs
import pandas as pd


# A股代码正则：sh.6xxxxx 或 sz.0xxxxx 或 sz.3xxxxx
_A_SHARE_PATTERN = re.compile(r"^(sh\.6|sz\.0|sz\.3)\d{5}$")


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
        fields="date,code,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="2",  # 前复权
    )
    data_list = []
    while (rs.error_code == "0") and rs.next():
        data_list.append(rs.get_row_data())

    if not data_list:
        return pd.DataFrame(columns=["date", "code", "open", "high", "low", "close", "volume"])

    df = pd.DataFrame(data_list, columns=rs.fields)
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df
```

**Step 2: 运行测试确认通过**

Run: `pytest tests/test_provider.py -v`
Expected: 全部 PASS

**Step 3: Commit**

```bash
git add src/data/provider.py tests/test_provider.py
git commit -m "feat: add baostock data provider with tests"
```

---

## Task 8: 扫描调度器 — 测试与实现

**Files:**
- Create: `tests/test_scanner.py`
- Create: `src/scanner.py`

**Step 1: 编写 scanner 测试**

```python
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
        mock_kline.return_value = pd.DataFrame([
            {"date": "2026-04-24", "code": "sh.600000",
             "open": 10.0, "high": 10.2, "low": 10.0, "close": 10.1, "volume": 100},
            {"date": "2026-04-25", "code": "sh.600000",
             "open": 10.1, "high": 10.2, "low": 9.0, "close": 10.15, "volume": 200},
        ])

        results = scan(date="2026-04-25")
        assert len(results) >= 1
        assert results[0]["pattern"] == "bullish_pinbar"
        assert results[0]["code"] == "sh.600000"

    @patch("src.scanner.get_kline")
    @patch("src.scanner.get_all_stocks")
    @patch("src.scanner.bs")
    def test_detects_engulfing_in_scan(self, mock_bs, mock_stocks, mock_kline):
        mock_bs.login.return_value = MagicMock(error_code="0")
        mock_stocks.return_value = [{"code": "sz.000001", "code_name": "平安银行"}]

        # 构造看涨吞没
        mock_kline.return_value = pd.DataFrame([
            {"date": "2026-04-24", "code": "sz.000001",
             "open": 10.3, "high": 10.4, "low": 10.0, "close": 10.1, "volume": 100},
            {"date": "2026-04-25", "code": "sz.000001",
             "open": 10.0, "high": 10.6, "low": 9.9, "close": 10.5, "volume": 200},
        ])

        results = scan(date="2026-04-25")
        assert any(r["pattern"] == "bullish_engulfing" for r in results)

    @patch("src.scanner.get_kline")
    @patch("src.scanner.get_all_stocks")
    @patch("src.scanner.bs")
    def test_empty_kline_no_crash(self, mock_bs, mock_stocks, mock_kline):
        mock_bs.login.return_value = MagicMock(error_code="0")
        mock_stocks.return_value = [{"code": "sh.600000", "code_name": "浦发银行"}]
        mock_kline.return_value = pd.DataFrame(
            columns=["date", "code", "open", "high", "low", "close", "volume"]
        )

        results = scan(date="2026-04-25")
        assert results == []
```

**Step 2: 运行测试确认失败**

Run: `pytest tests/test_scanner.py -v`
Expected: FAIL

**Step 3: 实现 scanner.py**

```python
import logging
from datetime import datetime, timedelta

import baostock as bs

from src.data.provider import get_all_stocks, get_kline
from src.patterns.pinbar import detect_pinbar
from src.patterns.engulfing import detect_engulfing

logger = logging.getLogger(__name__)


def scan(date: str = None, lookback_days: int = 30) -> list[dict]:
    """扫描全市场，检测 Pinbar 和吞没形态。

    Args:
        date: 扫描日期 YYYY-MM-DD，默认今天
        lookback_days: 往前拉取K线天数

    Returns:
        命中信号的列表
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    start_date = (datetime.strptime(date, "%Y-%m-%d") - timedelta(days=lookback_days + 15)).strftime("%Y-%m-%d")

    bs.login()
    try:
        stocks = get_all_stocks(date)
        logger.info(f"共获取 {len(stocks)} 只股票")

        results = []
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

            last_row = {"open": last["open"], "high": last["high"],
                        "low": last["low"], "close": last["close"]}
            prev_row = {"open": prev["open"], "high": prev["high"],
                        "low": prev["low"], "close": prev["close"]}

            # Pinbar 检测
            pinbar = detect_pinbar(last_row)
            if pinbar:
                body = abs(last["close"] - last["open"])
                total_range = last["high"] - last["low"]
                shadow = (min(last["open"], last["close"]) - last["low"]) if pinbar == "bullish" else (last["high"] - max(last["open"], last["close"]))
                results.append({
                    "date": last["date"],
                    "code": code,
                    "name": name,
                    "pattern": f"{pinbar}_pinbar",
                    "close": last["close"],
                    "volume": last["volume"],
                    "details": {
                        "body_ratio": round(body / total_range, 3) if total_range > 0 else 0,
                        "shadow_ratio": round(shadow / body, 2) if body > 0 else 0,
                    },
                })

            # 吞没检测
            engulfing = detect_engulfing(prev_row, last_row)
            if engulfing:
                results.append({
                    "date": last["date"],
                    "code": code,
                    "name": name,
                    "pattern": f"{engulfing}_engulfing",
                    "close": last["close"],
                    "volume": last["volume"],
                    "details": {},
                })

        logger.info(f"扫描完成，共发现 {len(results)} 个信号")
        return results
    finally:
        bs.logout()
```

**Step 4: 运行测试确认通过**

Run: `pytest tests/test_scanner.py -v`
Expected: 全部 PASS

**Step 5: Commit**

```bash
git add src/scanner.py tests/test_scanner.py
git commit -m "feat: add scanner orchestrator with tests"
```

---

## Task 9: CLI 入口

**Files:**
- Create: `src/cli.py`
- Create: `src/__main__.py`

**Step 1: 实现 CLI**

```python
import argparse
import csv
import logging
import os
import sys
from datetime import datetime

from tabulate import tabulate

from src.scanner import scan


def main():
    parser = argparse.ArgumentParser(description="A股 Price Action 形态扫描器")
    subparsers = parser.add_subparsers(dest="command")

    scan_parser = subparsers.add_parser("scan", help="扫描全市场形态信号")
    scan_parser.add_argument("--date", type=str, default=None, help="扫描日期 YYYY-MM-DD（默认今天）")
    scan_parser.add_argument("--direction", choices=["bullish", "bearish"], default=None, help="只显示指定方向信号")
    scan_parser.add_argument("--format", choices=["table", "csv"], default="table", help="输出格式（默认 table）")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "scan":
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

        results = scan(date=args.date)

        if args.direction:
            results = [r for r in results if r["pattern"].startswith(args.direction)]

        if not results:
            print("未发现符合条件的信号。")
            return

        # 输出 table
        table_data = [
            [r["date"], r["code"], r["name"], r["pattern"], r["close"], r["volume"]]
            for r in results
        ]
        headers = ["日期", "代码", "名称", "形态", "收盘价", "成交量"]

        if args.format == "table":
            print(tabulate(table_data, headers=headers, tablefmt="grid"))
        elif args.format == "csv":
            writer = csv.writer(sys.stdout)
            writer.writerow(headers)
            writer.writerows(table_data)

        # 自动保存 CSV
        scan_date = args.date or datetime.now().strftime("%Y-%m-%d")
        os.makedirs("output", exist_ok=True)
        output_path = f"output/scan_{scan_date}.csv"
        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(table_data)
        print(f"\n结果已保存到 {output_path}")


if __name__ == "__main__":
    main()
```

**Step 2: 创建 __main__.py 以支持 `python -m src`**

```python
from src.cli import main

main()
```

**Step 3: Commit**

```bash
git add src/cli.py src/__main__.py
git commit -m "feat: add CLI entry point with table/csv output"
```

---

## Task 10: 集成测试（真实 baostock 调用）

**Files:**
- Create: `tests/test_integration.py`

**Step 1: 编写集成测试（标记为 slow）**

```python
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
        stocks = get_all_stocks("2026-04-25")
        assert len(stocks) > 1000  # A股至少上千只
        assert all("code" in s for s in stocks)

    def test_get_kline_returns_valid_data(self):
        df = get_kline("sh.600000", "2026-04-01", "2026-04-25")
        assert len(df) > 0
        assert "open" in df.columns
        assert df.iloc[0]["open"] > 0
```

**Step 2: 运行集成测试**

Run: `pytest tests/test_integration.py -v -m slow`
Expected: PASS（需要网络连接）

**Step 3: 更新 pytest 配置，默认跳过 slow 测试**

在项目根目录创建 `pytest.ini`：

```ini
[pytest]
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
addopts = -m "not slow"
```

**Step 4: Commit**

```bash
git add tests/test_integration.py pytest.ini
git commit -m "test: add integration tests for baostock"
```

---

## Task 11: 端到端手动验证

**Step 1: 运行完整扫描（手动验证）**

Run: `python -m src scan --date 2026-04-25`
Expected: 控制台输出 table 格式的扫描结果，`output/scan_2026-04-25.csv` 文件生成

**Step 2: 验证输出文件内容**

Run: `head -5 output/scan_2026-04-25.csv`
Expected: CSV 格式，包含 日期/代码/名称/形态/收盘价/成交量

---

## Task 12: 定时运行脚本

**Files:**
- Create: `run_daily.sh`

**Step 1: 创建运行脚本**

```bash
#!/bin/bash
# 每日收盘后扫描脚本
# cron 配置: 30 16 * * 1-5 /path/to/project/run_daily.sh

cd "$(dirname "$0")"

source .venv/bin/activate 2>/dev/null || true

echo "=== $(date) 开始扫描 ==="
python -m src scan 2>&1
echo "=== $(date) 扫描完成 ==="
```

**Step 2: 添加执行权限**

Run: `chmod +x run_daily.sh`

**Step 3: Commit**

```bash
git add run_daily.sh
git commit -m "feat: add daily scan shell script for cron"
```

---

## 完成检查清单

- [ ] 所有单元测试通过：`pytest -v`
- [ ] 集成测试通过：`pytest -v -m slow`
- [ ] CLI 手动验证通过
- [ ] CSV 输出正常
- [ ] 代码已全部提交
