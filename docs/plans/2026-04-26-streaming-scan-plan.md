# 流式扫描与实时持久化实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将扫描逻辑重构为生成器模式，实现在全市场扫描过程中每发现一个信号就立即保存到 CSV 文件。

**Architecture:**
1. 将 `src/scanner.py` 中的 `scan()` 方法重构为 `yield` 生成器。
2. 重构 `src/cli.py` 中的写入逻辑，改为在迭代过程中追加写入文件并手动 `flush` 缓冲区。
3. 适配 `tests/test_scanner.py` 以支持迭代器。

**Tech Stack:** Python, Pandas, CSV, Pytest

---

### Task 1: 适配 Scanner 单元测试 (TDD)

**Files:**
- Modify: `tests/test_scanner.py`

**Step 1: 修改测试用例以适配迭代器**

```python
# 修改 tests/test_scanner.py
# 将结果判断从 results = scan(...) 后的长度检查，改为 list(scan(...)) 或迭代检查

def test_detects_pinbar_in_scan(self, mock_bs, mock_stocks, mock_kline):
    # ... mock 代码 ...
    results = list(scan(date="2026-04-25")) # 将生成器转为列表进行断言
    assert len(results) >= 1
    # ...
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_scanner.py -v`
Expected: FAIL (因为目前 scan 返回的是列表，虽然 list(list) 没问题，但我们要确保它能处理 Iterator)

**Step 3: Commit**

```bash
git add tests/test_scanner.py
git commit -m "test: update scanner tests to prepare for generator refactor"
```

---

### Task 2: 重构 Scanner 为生成器

**Files:**
- Modify: `src/scanner.py`

**Step 1: 修改 scan 函数实现**

```python
from typing import Iterator # 导入类型

def scan(date: str = None, lookback_days: int = 30) -> Iterator[dict]:
    # ...
    # 移除 results = []

    for i, stock in enumerate(stocks):
        # ... 检测逻辑 ...
        if pinbar:
            signal = { ... }
            yield signal # 实时吐出信号

        if engulfing:
            signal = { ... }
            yield signal # 实时吐出信号

    # 移除 return results
```

**Step 2: 运行测试验证通过**

Run: `pytest tests/test_scanner.py -v`
Expected: PASS (测试用例中的 list(scan(...)) 现在正常工作)

**Step 3: Commit**

```bash
git add src/scanner.py
git commit -m "refactor: change scanner.scan to a generator for streaming results"
```

---

### Task 3: CLI 实时写入逻辑实现

**Files:**
- Modify: `src/cli.py`

**Step 1: 重构 main 函数中的写入逻辑**

```python
# 在 cli.py 中
def main():
    # ...
    if args.command == "scan":
        # ...
        headers = ["日期", "代码", "名称", "形态", "收盘价", "成交量"]
        scan_date = args.date or datetime.now().strftime("%Y-%m-%d")
        output_path = f"output/scan_{scan_date}.csv"

        # 以追加模式打开文件
        with open(output_path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            # 检查文件是否为空，决定是否写表头
            if f.tell() == 0:
                writer.writerow(headers)

            found_any = False
            # 流式处理扫描结果
            for r in scan(date=args.date):
                if args.direction and not r["pattern"].startswith(args.direction):
                    continue

                found_any = True
                row_data = [r["date"], r["code"], r["name"], r["pattern"], r["close"], r["volume"]]

                # 实时写入并刷新
                writer.writerow(row_data)
                f.flush()

                # 可选：如果是 table 格式，可以考虑实时打印一行，或者最后打印总表
                # 为了保持简单，我们保持原有的 table 汇总打印逻辑，或者改为逐行打印
                print(f"发现信号: {r['code']} {r['name']} ({r['pattern']})")

        print(f"\n结果已实时保存到 {output_path}")
```

**Step 2: 手动验证逻辑**

运行一个小规模扫描并中途 Ctrl+C 停止，检查 `output/` 目录下的 CSV 是否已有数据。

**Step 3: Commit**

```bash
git add src/cli.py
git commit -m "feat: implement real-time CSV persistence in CLI"
```

---

### Task 4: 清理与优化

**Files:**
- Modify: `src/cli.py`

**Step 1: 完善控制台输出，去掉最后的汇总表格（因为已经实时打印了）或保留作为总结。**

**Step 2: 运行所有测试**

Run: `pytest tests/ -v`
Expected: PASS

**Step 3: Commit**

```bash
git add src/cli.py
git commit -m "chore: cleanup CLI output and finalize streaming feature"
```
