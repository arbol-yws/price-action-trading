# 价格行为形态名称中文化设计文档

## 背景
当前扫描器输出的形态名称为英文标识符（如 `bullish_pinbar`），不够直观。为了提升用户体验，特别是针对中文 A 股交易者，需要将形态名调整为中文描述。

## 目标
将形态识别结果中的 `pattern` 字段修改为更易读的中文格式，并确保现有的命令行过滤功能不受影响。

## 映射规则

| 原始英文名 | 目标中文名 |
|---|---|
| `bullish_pinbar` | 看涨pinbar |
| `bearish_pinbar` | 看跌pinbar |
| `bullish_engulfing` | 看涨吞没 |
| `bearish_engulfing` | 看跌吞没 |

## 实施方案

### 1. 修改 `src/scanner.py`
在 `yield` 信号字典前，根据检测结果动态设置中文名称。
- Pinbar 的处理逻辑中：`f"{pinbar}_pinbar"` -> 映射为中文。
- Engulfing 的处理逻辑中：`f"{engulfing}_engulfing"` -> 映射为中文。

### 2. 修改 `src/cli.py`
为了保持现有的命令行参数习惯（`--direction bullish/bearish`），需要适配过滤逻辑。
- 逻辑调整：如果用户指定了 `bullish`，则匹配以 `看涨` 开头的形态名；如果指定了 `bearish`，则匹配以 `看跌` 开头的形态名。

### 3. 适配测试 `tests/test_scanner.py`
更新单元测试中的断言，使其验证中文形态名。

## 影响评估
- CSV 文件：`形态` 列将显示中文，更方便在 Excel 中查看。
- CLI 控制台：实时输出将显示中文形态名。
