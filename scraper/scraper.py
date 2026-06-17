"""
主爬虫模块
负责会话管理、页面请求、数据抓取和保存
"""

import csv
import json
import os
import random
import time
from typing import List, Dict, Optional, Tuple

import requests

from .categories import (
    CATEGORIES,
    CATEGORY_NAMES,
    BASE_URL,
    EQUIPMENT_LIST_URL,
)
from .parser import parse_list_page, parse_detail_page, get_total_pages
from .verifier import verify_session, fetch_page


class BadmintonCNScraper:
    """中羽在线装备评价数据爬虫"""

    def __init__(self, output_dir: str = "output", delay_range: Tuple[float, float] = (0.3, 1.0)):
        """
        初始化爬虫

        Args:
            output_dir: 输出目录路径
            delay_range: 请求之间的随机延迟范围（秒）
        """
        self.output_dir = output_dir
        self.delay_range = delay_range
        self.session = self._create_session()

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

    def _create_session(self) -> requests.Session:
        """创建请求会话，设置默认请求头"""
        s = requests.Session()
        s.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/125.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': f'{EQUIPMENT_LIST_URL}?class=3',
        })
        return s

    def _random_delay(self):
        """随机延迟，避免请求过快"""
        time.sleep(random.uniform(*self.delay_range))

    def scrape(self, category: str = "羽毛球鞋", max_pages: Optional[int] = None) -> List[Dict]:
        """
        爬取指定品类的装备数据

        Args:
            category: 品类名称（如 "羽毛球鞋"、"羽毛球拍"）
            max_pages: 最大爬取页数，None 表示不限制

        Returns:
            装备数据列表
        """
        if category not in CATEGORIES:
            raise ValueError(f"不支持的品类: {category}，可选: {list(CATEGORIES.keys())}")

        category_id = CATEGORIES[category]
        print(f"{'=' * 60}")
        print(f"中羽在线装备评价数据爬虫")
        print(f"品类: {category} (ID={category_id})")
        print(f"{'=' * 60}")

        # Step 1: 初始验证
        print(f"\n[1/4] 通过初始验证...", flush=True)
        ok = verify_session(self.session, f'{EQUIPMENT_LIST_URL}?class={category_id}')
        if not ok:
            print("  ✗ 初始验证失败！")
            return []
        print("  ✓ 验证通过", flush=True)

        # Step 2: 获取总页数
        print(f"\n[2/4] 获取总页数...", flush=True)
        html = fetch_page(self.session, f'{EQUIPMENT_LIST_URL}?class={category_id}')
        if not html:
            print("  ✗ 获取列表页失败")
            return []
        total_pages = get_total_pages(html)
        if max_pages:
            total_pages = min(total_pages, max_pages)
        print(f"  共 {total_pages} 页", flush=True)

        # Step 3: 收集装备链接
        print(f"\n[3/4] 收集装备链接...", flush=True)
        all_links = []
        seen_urls = set()

        for page_num in range(1, total_pages + 1):
            url = f'{EQUIPMENT_LIST_URL}?class={category_id}&page={page_num}'
            print(f"  第{page_num}/{total_pages}页...", end=' ', flush=True)

            page_html = fetch_page(self.session, url)
            if not page_html:
                print("获取失败，跳过", flush=True)
                continue

            items = parse_list_page(page_html)
            new_count = 0
            for item in items:
                if item['url'] not in seen_urls:
                    seen_urls.add(item['url'])
                    all_links.append(item)
                    new_count += 1

            print(f"找到 {len(items)} 个，新增 {new_count}", flush=True)

            if not items:
                print("  无更多数据，停止", flush=True)
                break

            self._random_delay()

        print(f"\n  共收集 {len(all_links)} 个装备链接", flush=True)

        # Step 4: 爬取详情
        print(f"\n[4/4] 爬取装备详情...", flush=True)
        all_data = []
        failed = []

        for i, item in enumerate(all_links):
            url = item['url']
            name = item['name']
            print(f"  [{i + 1}/{len(all_links)}] {name}...", end=' ', flush=True)

            detail_html = fetch_page(self.session, url)
            if not detail_html:
                print("✗ 失败", flush=True)
                failed.append(url)
                continue

            data = parse_detail_page(detail_html, url)

            # 补充从列表页提取的品牌和名称
            if not data['name']:
                data['name'] = item.get('name', '')
            if not data['brand']:
                data['brand'] = item.get('brand', '')

            # 添加品类信息
            data['category'] = category
            data['category_id'] = category_id

            all_data.append(data)

            score = data.get('total_score') or '?'
            price = f"¥{data['min_price']}" if data.get('min_price') else '?'
            print(f"✓ 评分:{score} 价格:{price}", flush=True)

            self._random_delay()

        # 打印统计
        if all_data:
            print(f"\n{'=' * 60}", flush=True)
            print(f"✓ 爬取完成！", flush=True)
            print(f"  成功: {len(all_data)} 条", flush=True)
            print(f"  失败: {len(failed)} 条", flush=True)

            scored = [d for d in all_data if d.get('total_score')]
            if scored:
                scores = [float(d['total_score']) for d in scored]
                print(f"  有评分: {len(scored)} 条", flush=True)
                print(f"  最高分: {max(scores)}", flush=True)
                print(f"  最低分: {min(scores)}", flush=True)
                print(f"  平均分: {sum(scores) / len(scores):.1f}", flush=True)

            priced = [d for d in all_data if d.get('min_price')]
            if priced:
                prices = [int(d['min_price']) for d in priced]
                print(f"  有价格: {len(priced)} 条", flush=True)
                print(f"  最低价: ¥{min(prices)}", flush=True)
                print(f"  最高价: ¥{max(prices)}", flush=True)
                print(f"  平均价: ¥{sum(prices) // len(prices)}", flush=True)
            print(f"{'=' * 60}", flush=True)

        return all_data

    def save_csv(self, data: List[Dict], filename: str = "badminton_data.csv"):
        """保存数据为 CSV 格式"""
        if not data:
            print("无数据可保存")
            return

        filepath = os.path.join(self.output_dir, filename)
        fieldnames = [
            'name', 'brand', 'category', 'category_id',
            'total_score', 'total_reviews',
            'star_5_pct', 'star_4_pct', 'star_3_pct', 'star_2_pct', 'star_1_pct',
            'min_price', 'avg_price', 'url',
        ]

        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(data)

        print(f"  CSV 已保存: {os.path.abspath(filepath)}")

    def save_json(self, data: List[Dict], filename: str = "badminton_data.json"):
        """保存数据为 JSON 格式"""
        if not data:
            print("无数据可保存")
            return

        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"  JSON 已保存: {os.path.abspath(filepath)}")
