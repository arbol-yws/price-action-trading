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
    scan_parser.add_argument("--format", choices=["text", "table"], default="text", help="控制台输出格式 (默认: text)")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "scan":
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

        scan_date = args.date or datetime.now().strftime("%Y-%m-%d")
        os.makedirs("output", exist_ok=True)
        output_path = f"output/scan_{scan_date}.csv"
        headers = ["日期", "代码", "名称", "形态", "收盘价", "成交量", "振幅%"]

        print(f"开始扫描 {scan_date} 的信号...")
        print(f"结果将实时保存到: {output_path}")

        count = 0
        signals_list = []
        with open(output_path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            # 如果文件是空的，写入表头
            if f.tell() == 0:
                writer.writerow(headers)

            for signal in scan(date=args.date):
                # 方向过滤
                if args.direction:
                    prefix = "看涨" if args.direction == "bullish" else "看跌"
                    if not signal["pattern"].startswith(prefix):
                        continue

                # 写入 CSV
                row = [
                    signal["date"],
                    signal["code"],
                    signal["name"],
                    signal["pattern"],
                    signal["close"],
                    signal["volume"],
                    signal["amplitude"]
                ]
                writer.writerow(row)
                f.flush()

                # 实时打印到控制台 (简单反馈)
                print(f"发现信号: {signal['code']} {signal['name']} ({signal['pattern']}) 振幅: {signal['amplitude']}%")

                if args.format == "table":
                    signals_list.append(row)

                count += 1

        if count > 0:
            if args.format == "table":
                print("\n所有发现的信号汇总:")
                print(tabulate(signals_list, headers=headers, tablefmt="grid"))
            print(f"\n扫描完成，共发现 {count} 个信号。")
        else:
            print("\n扫描完成，未发现符合条件的信号。")


if __name__ == "__main__":
    main()
