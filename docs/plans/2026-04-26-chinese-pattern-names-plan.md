# 形态名称中文化实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 将扫描出的形态名称改为中文（如“看涨pinbar”），并适配 CLI 过滤逻辑。

**Architecture:**
1. 在 `src/scanner.py` 中建立英文到中文的映射。
2. 在 `src/cli.py` 中修改过滤逻辑，将 `bullish/bearish` 参数映射到中文前缀。
3. 更新 `tests/test_scanner.py` 中的断言。

**Tech Stack:** Python, Pytest

---

### Task 1: 适配单元测试 (TDD)

**Files:**
- Modify: `tests/test_scanner.py`

**Step 1: 修改测试断言以期待中文名称**

```python
# 修改 tests/test_scanner.py
def test_detects_pinbar_in_scan(...):
    # ...
    assert any(r["pattern"] == "看涨pinbar" for r in results)

def test_detects_engulfing_in_scan(...):
    # ...
    assert any(r["pattern"] == "看涨吞没" for r in results)
```

**Step 2: 运行测试验证失败**

Run: `./.venv/bin/python3 -m pytest tests/test_scanner.py -v`
Expected: FAIL (因为目前还是英文名)

**Step 3: Commit**

```bash
git add tests/test_scanner.py
git commit -m "test: update scanner tests to expect Chinese pattern names"
```

---

### Task 2: 实现 Scanner 层中文化

**Files:**
- Modify: `src/scanner.py`

**Step 1: 修改 scan 函数中的 pattern 命名逻辑**

```python
# 在 src/scanner.py 中
# 修改 Pinbar 部分
pattern_name = "看涨pinbar" if pinbar == "bullish" else "看跌pinbar"
yield {
    # ...
    "pattern": pattern_name,
    # ...
}

# 修改 Engulfing 部分
pattern_name = "看涨吞没" if engulfing == "bullish" else "看跌吞没"
yield {
    # ...
    "pattern": pattern_name,
    # ...
}
```

**Step 2: 运行测试验证通过**

Run: `./.venv/bin/python3 -m pytest tests/test_scanner.py -v`
Expected: PASS

**Step 3: Commit**

```bash
git add src/scanner.py
git commit -m "feat: change pattern names to Chinese in scanner"
```

---

### Task 3: 适配 CLI 过滤逻辑

**Files:**
- Modify: `src/cli.py`

**Step 1: 修改 main 函数中的方向过滤逻辑**

```python
# 在 src/cli.py 中
# 将原有的: if args.direction and not signal["pattern"].startswith(args.direction):
# 修改为支持中文前缀匹配

if args.direction:
    prefix = "看涨" if args.direction == "bullish" else "看跌"
    if not signal["pattern"].startswith(prefix):
        continue
```

**Step 2: 手动验证过滤功能**

运行：`./.venv/bin/python3 -m src scan --date 2025-01-24 --direction bullish`
验证输出是否仅包含“看涨”开头的信号。

**Step 3: Commit**

```bash
git add src/cli.py
git commit -m "feat: adapt CLI filtering for Chinese pattern names"
```

---

### Task 4: 最终回归测试

**Step 1: 运行所有非 slow 测试**

Run: `./.venv/bin/python3 -m pytest -v -m "not slow"`
Expected: ALL PASS

**Step 2: Commit**

```bash
git commit --allow-empty -m "chore: final verification of Chinese naming refactor"
```
