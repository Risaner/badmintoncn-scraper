"""
中羽在线装备评价数据爬虫 - 主入口
"""

import argparse
import json
import os
import csv
import logging

from .config import CATEGORY_URLS
from .spider import BadmintonCNSpider
from .utils import setup_logging

logger = logging.getLogger(__name__)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def save_json(data, filepath):
    """保存为 JSON"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"已保存 JSON: {filepath}")


def save_csv(data, filepath):
    """保存为 CSV"""
    if not data:
        logger.warning("无数据可保存")
        return
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    keys = data[0].keys()
    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
    logger.info(f"已保存 CSV: {filepath}")


def main():
    setup_logging()

    parser = argparse.ArgumentParser(description="中羽在线装备评价数据爬虫")
    parser.add_argument(
        "--category",
        choices=list(CATEGORY_URLS.keys()),
        default="racket",
        help="装备类别（默认: racket）",
    )
    parser.add_argument(
        "--pages", type=int, default=3, help="最大抓取页数（默认: 3）"
    )
    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="输出格式（默认: json）",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="输出文件路径（默认: output/<category>.<format>）",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=2.0,
        help="请求间隔秒数（默认: 2.0）",
    )

    args = parser.parse_args()

    # 输出路径
    if args.output:
        output_path = args.output
    else:
        output_path = os.path.join(OUTPUT_DIR, f"{args.category}.{args.format}")

    spider = BadmintonCNSpider(delay=args.delay)
    try:
        data = spider.scrape_category(args.category, max_pages=args.pages)

        if not data:
            logger.warning("未抓取到任何数据")
            return

        if args.format == "json":
            save_json(data, output_path)
        else:
            save_csv(data, output_path)

        logger.info(f"完成！共抓取 {len(data)} 条评价")
    finally:
        spider.close()


if __name__ == "__main__":
    main()
