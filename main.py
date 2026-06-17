"""
中羽在线装备评价数据爬虫 - 主入口

使用方法:
    python main.py                          # 默认爬取羽毛球鞋
    python main.py --category 羽毛球拍      # 指定品类
    python main.py --output data --delay 1  # 指定输出目录和延迟
    python main.py --max-pages 5            # 限制爬取页数
"""

import argparse
import sys

from scraper.categories import CATEGORY_LIST
from scraper.scraper import BadmintonCNScraper


def main():
    parser = argparse.ArgumentParser(
        description="中羽在线装备评价数据爬虫",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                           # 爬取羽毛球鞋数据
  python main.py -c 羽毛球拍               # 爬取羽毛球拍数据
  python main.py -c 球拍线 -o data         # 爬取球拍线数据，保存到data目录
  python main.py -c 羽毛球 -d 1.0 -m 5    # 爬取羽毛球，延迟1秒，最多5页

支持的品类:
  """ + "、".join(CATEGORY_LIST),
    )

    parser.add_argument(
        "--category", "-c",
        default="羽毛球鞋",
        choices=CATEGORY_LIST,
        help="装备品类名称 (默认: 羽毛球鞋)",
    )
    parser.add_argument(
        "--output", "-o",
        default="output",
        help="输出目录路径 (默认: output)",
    )
    parser.add_argument(
        "--delay", "-d",
        type=float,
        default=0.5,
        help="最小请求延迟，单位秒 (默认: 0.5)",
    )
    parser.add_argument(
        "--max-pages", "-m",
        type=int,
        default=None,
        help="最大爬取页数 (默认: 无限制)",
    )

    args = parser.parse_args()

    # 创建爬虫实例
    scraper = BadmintonCNScraper(
        output_dir=args.output,
        delay_range=(args.delay, args.delay + 0.5),
    )

    # 执行爬取
    try:
        data = scraper.scrape(
            category=args.category,
            max_pages=args.max_pages,
        )
    except KeyboardInterrupt:
        print("\n\n用户中断，正在保存已爬取的数据...")
        data = []

    # 保存结果
    if data:
        # 生成文件名
        safe_name = args.category.replace("/", "_").replace("\\", "_")
        csv_name = f"badminton_{safe_name}_data.csv"
        json_name = f"badminton_{safe_name}_data.json"

        scraper.save_csv(data, csv_name)
        scraper.save_json(data, json_name)

        print(f"\n完成！共 {len(data)} 条数据已保存到 {args.output}/ 目录")
    else:
        print("\n未获取到任何数据")

    return 0


if __name__ == "__main__":
    sys.exit(main())
