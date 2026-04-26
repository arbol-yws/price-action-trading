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
