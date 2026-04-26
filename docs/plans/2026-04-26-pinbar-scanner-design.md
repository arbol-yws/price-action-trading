# Pinbar Scanner 设计文档

## 概述

基于 Price Action 理论，使用 baostock 免费 API 获取 A 股日 K 线数据，自动扫描全市场股票中出现 Pinbar 和吞没形态的标的。

## 需求

| 项 | 决定 |
|---|---|
| 监控范围 | 全市场 A 股（~5000 只） |
| 数据源 | baostock，日 K 线，前复权 |
| 检测形态 | Pinbar（看涨/看跌）+ 吞没形态（Engulfing） |
| 输出方式 | CLI 命令行 table + CSV 文件 |
| 运行方式 | 手动执行 + cron 定时（收盘后 16:30） |
| 过滤逻辑 | MVP 仅做形态识别，不含趋势/关键位过滤 |

## 项目结构

```
price-action-trading/
├── note/                          # 知识点笔记
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   └── provider.py            # baostock 数据获取封装
│   ├── patterns/
│   │   ├── __init__.py
│   │   ├── pinbar.py              # Pinbar 检测
│   │   └── engulfing.py           # 吞没形态检测
│   ├── scanner.py                 # 扫描调度器
│   └── cli.py                     # CLI 入口
├── output/                        # 扫描结果输出
├── logs/                          # 运行日志
├── requirements.txt
└── README.md
```

## 模块设计

### 1. 数据获取层 (`src/data/provider.py`)

两个核心方法：

**`get_all_stocks(date: str) -> list[str]`**
- 调用 `bs.query_all_stock(date)` 获取全部 A 股代码
- 过滤规则：只保留 `sh.6xxxxx`、`sz.0xxxxx`、`sz.3xxxxx`
- 过滤 ST 股票

**`get_kline(code: str, start_date: str, end_date: str) -> pd.DataFrame`**
- 调用 `bs.query_history_k_data_plus()`
- 字段：`date, code, open, high, low, close, volume`
- 频率：`d`（日 K），复权：`2`（前复权）
- 返回 DataFrame，数值列转为 float
- 默认拉取最近 30 个交易日

### 2. 形态识别引擎

#### Pinbar 检测 (`src/patterns/pinbar.py`)

`detect_pinbar(row: dict) -> Optional[str]`

看涨 Pinbar 条件：
1. `lower_shadow >= body * 2.0`（下影线 >= 实体 2 倍）
2. 收盘在 K 线上部 60%（`close > low + total_range * 0.6`）
3. `upper_shadow < body * 1.0`（上影线较短）
4. `body / total_range < 0.35`（实体占比小）

看跌 Pinbar：对称反向逻辑。

#### 吞没形态 (`src/patterns/engulfing.py`)

`detect_engulfing(prev: dict, curr: dict) -> Optional[str]`

看涨吞没条件：
1. 前一根阴线，当前阳线
2. 当前实体完全包住前一根实体
3. 当前实体 > 前一根实体 * 1.2

看跌吞没：对称反向。

### 3. 扫描调度器 (`src/scanner.py`)

```python
def scan(date=None, lookback_days=30) -> list[dict]:
    # 1. bs.login()
    # 2. get_all_stocks(date)
    # 3. 遍历每只股票：拉 K 线 → 检测形态 → 记录命中
    # 4. bs.logout()
    # 5. 返回结果列表
```

结果结构：
```python
{
    "date": "2026-04-25",
    "code": "sh.600000",
    "pattern": "bullish_pinbar",
    "close": 8.52,
    "volume": 12345678,
    "details": {"body_ratio": 0.15, "shadow_ratio": 3.2}
}
```

### 4. CLI 入口 (`src/cli.py`)

```bash
python -m src.cli scan                        # 扫描今天
python -m src.cli scan --date 2026-04-25      # 扫描指定日期
python -m src.cli scan --direction bullish    # 只看涨信号
python -m src.cli scan --format csv           # CSV 输出（默认 table）
```

### 5. 输出

- 控制台：table 格式（tabulate）
- 文件：自动保存 `output/scan_YYYY-MM-DD.csv`

### 6. 定时运行

```bash
# cron: 周一至周五 16:30 执行
30 16 * * 1-5 cd /path/to/project && python -m src.cli scan >> logs/scan.log 2>&1
```

## 依赖

```
baostock
pandas
tabulate
```

## 后续迭代方向

1. 趋势判断模块（HH/HL、LH/LL 结构识别）
2. 关键位识别（支撑阻力、前高前低）
3. 三者共振过滤（趋势 + 关键位 + 形态）
4. 信号强度评分
5. 消息推送通知
6. SQLite 缓存加速
