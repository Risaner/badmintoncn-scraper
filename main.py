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
import os

from scraper.scraper import BadmintonCNScraper
from scraper.categories import CATEGORIES, CATEGORY_LIST


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='中羽在线装备评价数据爬虫',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                           # 爬取羽毛球鞋数据
  python main.py -c 羽毛球拍               # 爬取羽毛球拍数据
  python main.py -c 球拍线 -o data         # 爬取球拍线数据，保存到data目录
  python main.py -c 羽毛球 -d 1.0 -m 5    # 爬取羽毛球，延迟1秒，最多5页

支持的品类:
  """ + "、".join(CATEGORY_LIST)
    )

    parser.add_argument(
        '--category', '-c',
        type=str,
        default='羽毛球鞋',
        choices=CATEGORY_LIST,
        help='装备品类名称 (默认: 羽毛球鞋)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        default='output',
        help='输出目录路径 (默认: output)'
    )

    parser.add_argument(
        '--delay', '-d',
        type=float,
        default=0.5,
        help='最小请求延迟，单位秒 (默认: 0.5)'
    )

    parser.add_argument(
        '--max-pages', '-m',
        type=int,
        default=None,
        help='最大爬取页数 (默认: 无限制)'
    )

    return parser.parse_args()


def print_summary(data: list, category: str):
    """
    打印爬取结果摘要
    
    Args:
        data: 爬取的数据列表
        category: 品类名称
    """
    print("\n" + "=" * 60)
    print(f"爬取结果摘要 - {category}")
    print("=" * 60)
    print(f"总计装备数量: {len(data)}")

    if not data:
        print("没有爬取到数据")
        return

    # 统计有评分的装备数量
    scored = [d for d in data if d.get('overall_score')]
    print(f"有评分的装备: {len(scored)}")

    if scored:
        scores = [float(d['overall_score']) for d in scored if d['overall_score']]
        if scores:
            avg_score = sum(scores) / len(scores)
            print(f"平均综合评分: {avg_score:.1f}")

    # 统计有评价的装备数量
    reviewed = [d for d in data if d.get('review_count') and d['review_count'] != '']
    print(f"有评价的装备: {len(reviewed)}")

    # 品牌分布
    brands = {}
    for d in data:
        brand = d.get('brand', '未知')
        if brand:
            brands[brand] = brands.get(brand, 0) + 1

    if brands:
        print(f"\n品牌分布 (Top 5):")
        sorted_brands = sorted(brands.items(), key=lambda x: x[1], reverse=True)[:5]
        for brand, count in sorted_brands:
            print(f"  {brand}: {count} 款")

    print("=" * 60)


def main():
    """主函数"""
    args = parse_args()

    # 获取品类ID
    category_id = CATEGORIES.get(args.category)
    if category_id is None:
        print(f"[错误] 未知品类: {args.category}")
        print(f"支持的品类: {', '.join(CATEGORY_LIST)}")
        sys.exit(1)

    # 设置最小延迟
    min_delay = max(args.delay, 0.1)  # 最小0.1秒
    max_delay = min_delay + 0.5       # 最大延迟 = 最小 + 0.5
    delay_range = (min_delay, max_delay)

    print(f"中羽在线装备评价数据爬虫")
    print(f"品类: {args.category} (ID: {category_id})")
    print(f"输出目录: {args.output}")
    print(f"请求延迟: {min_delay:.1f}s - {max_delay:.1f}s")
    if args.max_pages:
        print(f"最大页数: {args.max_pages}")
    print()

    # 创建爬虫实例
    scraper = BadmintonCNScraper(
        output_dir=args.output,
        delay_range=delay_range
    )

    # 执行爬取
    try:
        data = scraper.scrape(
            category=category_id,
            max_pages=args.max_pages
        )
    except KeyboardInterrupt:
        print("\n[中断] 用户取消爬取")
        sys.exit(0)
    except Exception as e:
        print(f"\n[错误] 爬取过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    if not data:
        print("[警告] 没有爬取到任何数据")
        sys.exit(0)

    # 保存数据
    category_safe = args.category.replace('/', '_').replace('\\', '_')
    csv_file = scraper.save_csv(data, f"{category_safe}_data.csv")
    json_file = scraper.save_json(data, f"{category_safe}_data.json")

    # 打印摘要
    print_summary(data, args.category)

    print(f"\n数据已保存:")
    print(f"  CSV:  {csv_file}")
    print(f"  JSON: {json_file}")


if __name__ == '__main__':
    main()
