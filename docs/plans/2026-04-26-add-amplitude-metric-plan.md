# 增加振幅指标实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 在扫描结果中增加“振幅(%)”列，计算公式为 (最高-最低)/前收盘*100。

**Architecture:**
1. 修改 `provider.py` 以获取 `preclose` 字段。
2. 在 `scanner.py` 中增加振幅计算逻辑。
3. 更新 `cli.py` 以展示新字段。

**Tech Stack:** Python, Pandas, Baostock

---

### Task 1: 更新数据层 (Provider)

**Files:**
- Modify: `src/data/provider.py`
- Modify: `tests/test_provider.py`

**Step 1: 修改测试用例以期待新字段**

在 `tests/test_provider.py` 中更新 `rows` 和 `mock_rs.fields`，加入 `preclose`。

**Step 2: 运行测试验证失败**

Run: `./.venv/bin/python3 -m pytest tests/test_provider.py -v`
Expected: FAIL (因为 Provider 还没改字段)

**Step 3: 修改 Provider 实现**

```python
# src/data/provider.py
def get_kline(code, start_date, end_date):
    rs = bs.query_history_k_data_plus(
        # ...
        fields="date,code,open,high,low,close,preclose,volume", # 加入 preclose
        # ...
    )
    # ...
    for col in ["open", "high", "low", "close", "preclose", "volume"]: # 处理类型转换
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df
```

**Step 4: 运行测试验证通过**

Run: `./.venv/bin/python3 -m pytest tests/test_provider.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add src/data/provider.py tests/test_provider.py
git commit -m "feat: add preclose field to data provider"
```

---

### Task 2: 更新扫描器逻辑 (Scanner)

**Files:**
- Modify: `src/scanner.py`
- Modify: `tests/test_scanner.py`

**Step 1: 修改测试用例 mock 数据**

在 `tests/test_scanner.py` 中，为 `mock_kline` 的 DataFrame 加入 `preclose` 列和数据。

**Step 2: 运行测试验证失败**

Run: `./.venv/bin/python3 -m pytest tests/test_scanner.py -v`

**Step 3: 实现振幅计算**

```python
# src/scanner.py
def scan(...):
    # ...
    # 在 yield 前计算振幅
    preclose = last["preclose"]
    high = last["high"]
    low = last["low"]
    amplitude = round((high - low) / preclose * 100, 2) if preclose > 0 else 0.0

    # 在 yield 的字典中加入 amplitude 字段
```

**Step 4: 运行测试验证通过**

Run: `./.venv/bin/python3 -m pytest tests/test_scanner.py -v`

**Step 5: Commit**

```bash
git add src/scanner.py tests/test_scanner.py
git commit -m "feat: implement amplitude calculation in scanner"
```

---

### Task 3: 更新命令行展示 (CLI)

**Files:**
- Modify: `src/cli.py`

**Step 1: 更新 UI 字段**

```python
# src/cli.py
def main():
    # ...
    headers = ["日期", "代码", "名称", "形态", "收盘价", "振幅(%)", "成交量"] # 加入振幅
    # ...
    # 修改信号处理循环，提取 amplitude 并加入 row
    row = [
        # ...
        signal["close"],
        signal["amplitude"], # 加入这一行
        signal["volume"]
    ]
```

**Step 2: 手动验证**

运行一个小规模扫描，观察控制台是否出现了“振幅(%)”列，且数值正确保留 2 位小数。

**Step 3: Commit**

```bash
git add src/cli.py
git commit -m "feat: show amplitude column in CLI and CSV output"
```

---

### Task 4: 最终回归测试

**Step 1: 运行所有非 slow 测试**

Run: `./.venv/bin/python3 -m pytest -v -m "not slow"`
Expected: ALL PASS

**Step 2: Commit**

```bash
git commit --allow-empty -m "chore: final verification of amplitude feature"
```
