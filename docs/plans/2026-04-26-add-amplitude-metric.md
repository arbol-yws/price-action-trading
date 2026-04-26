# 在扫描结果中增加振幅指标设计文档

## 背景
用户希望在发现形态信号（Pinbar 或吞没）时，能够同时看到该股票当天的振幅。振幅能够帮助交易者判断该信号是否有足够的波动强度支持。

## 目标
在控制台输出、CSV 文件记录中增加“振幅(%)”列，计算方式采用标准振幅，结果保留 2 位小数。

## 设计细节

### 1. 数据获取层更新 (`src/data/provider.py`)
- 修改 `get_kline` 函数，将 `baostock` 查询字段列表由：
  `date,code,open,high,low,close,volume`
  更新为：
  `date,code,open,high,low,close,preclose,volume`
- 确保 `preclose` 字段也被转换为 `float` 类型。

### 2. 扫描器逻辑更新 (`src/scanner.py`)
- 在处理每只股票的 K 线数据时，获取最后一根 K 线的 `high`, `low`, `preclose`。
- 计算振幅：`amplitude = (high - low) / preclose * 100`。
- 处理特殊情况：如果 `preclose` 为 0 或缺失，振幅设为 0。
- 将计算出的 `amplitude`（保留 2 位小数）加入 `yield` 的结果字典中。

### 3. CLI 入口更新 (`src/cli.py`)
- 更新 `headers` 列表，加入 `"振幅(%)"`。
- 在 `main` 函数循环中，从 `signal` 字典中提取 `amplitude` 并加入行数据。
- 确保实时打印和汇总表格均包含此列。

## 影响范围
- `src/data/provider.py`: 字段变更。
- `src/scanner.py`: 逻辑计算增加。
- `src/cli.py`: UI 展示变更。
- `tests/test_provider.py` & `tests/test_scanner.py`: 需要 mock 增加的 `preclose` 字段。

## 进度
- 设计阶段：已完成
- 实施阶段：待开始
