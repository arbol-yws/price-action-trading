#!/bin/bash
# 每日收盘后扫描脚本
# 使用方法: ./run_daily.sh
# cron 配置示例 (周一至周五 16:30):
# 30 16 * * 1-5 /Volumes/personal_folder/code/projects/price-action-trading/run_daily.sh >> /Volumes/personal_folder/code/projects/price-action-trading/logs/cron.log 2>&1

# 获取脚本所在目录
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

# 确保日志目录存在
mkdir -p logs

echo "=== $(date) 开始扫描 ==="
# 使用虚拟环境运行扫描
./.venv/bin/python3 -m src scan
echo "=== $(date) 扫描完成 ==="
