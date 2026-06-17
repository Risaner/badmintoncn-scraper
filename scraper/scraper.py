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
from bs4 import BeautifulSoup

from .categories import (
    CATEGORIES,
    CATEGORY_NAMES,
    BASE_URL,
    EQUIPMENT_LIST_URL,
    EQUIPMENT_DETAIL_URL,
)
from .parser import parse_list_page, parse_detail_page, get_total_pages
from .verifier import verify_session


class BadmintonCNScraper:
    """中羽在线装备评价数据爬虫"""

    def __init__(self, output_dir: str = "output", delay_range: Tuple[float, float] = (0.3, 1.0)):
        """
        初始化爬虫
        
        Args:
            output_dir: 输出目录路径
            delay_range: 请求延迟范围 (最小秒数, 最大秒数)
        """
        self.output_dir = output_dir
        self.delay_range = delay_range
        self.session = requests.Session()
        self._setup_session()

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

    def _setup_session(self):
        """设置请求会话的默认头部"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Referer': BASE_URL,
        })

    def _random_delay(self):
        """随机延迟，避免请求过于频繁"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)

    def _get_page(self, url: str, retries: int = 3) -> Optional[str]:
        """
        请求页面内容，带重试机制
        
        Args:
            url: 页面URL
            retries: 最大重试次数
            
        Returns:
            页面HTML内容，失败时返回 None
        """
        for attempt in range(retries):
            try:
                self._random_delay()
                resp = self.session.get(url, timeout=20)
                resp.encoding = 'utf-8'

                if resp.status_code == 200:
                    return resp.text
                elif resp.status_code == 403:
                    print(f"[警告] 请求被拒绝 (403)，尝试验证会话...")
                    verify_session(self.session, url)
                else:
                    print(f"[警告] 请求失败，状态码: {resp.status_code}")

            except requests.RequestException as e:
                print(f"[错误] 请求出错 (尝试 {attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避

        return None

    def _fetch_list_page(self, category_id: int, page: int = 1) -> Tuple[List[Dict], int]:
        """
        获取装备列表页
        
        Args:
            category_id: 品类ID
            page: 页码
            
        Returns:
            (装备列表, 总页数) 元组
        """
        url = f"{EQUIPMENT_LIST_URL}?class={category_id}&page={page}"
        print(f"[爬取] 列表页: {url}")

        html = self._get_page(url)
        if not html:
            return [], 0

        # 首次访问时验证会话
        if page == 1:
            verify_session(self.session, url)

        items = parse_list_page(html)
        total_pages = get_total_pages(html) if page == 1 else 0

        return items, total_pages

    def _fetch_detail_page(self, item: Dict, category_id: int) -> Optional[Dict]:
        """
        获取装备详情页数据
        
        Args:
            item: 包含 url 和 name 的装备信息
            category_id: 品类ID
            
        Returns:
            解析后的装备数据字典，失败时返回 None
        """
        url = item.get('url', '')
        if not url:
            return None

        print(f"[爬取] 详情页: {item.get('name', '未知')} - {url}")

        html = self._get_page(url)
        if not html:
            return None

        data = parse_detail_page(html, url)

        # 补充品类信息
        if not data.get('category'):
            data['category'] = CATEGORY_NAMES.get(category_id, '')
        if not data.get('category_id'):
            data['category_id'] = category_id

        # 如果详情页没有品牌，尝试从列表页名称提取
        if not data.get('brand') and item.get('name'):
            from .parser import extract_brand_from_name
            data['brand'] = extract_brand_from_name(item['name'])

        # 如果详情页没有名称，使用列表页名称
        if not data.get('name') and item.get('name'):
            data['name'] = item['name'].replace('\n', ' ').strip()

        return data

    def scrape(self, category: int = 3, max_pages: Optional[int] = None) -> List[Dict]:
        """
        爬取指定品类的装备数据
        
        Args:
            category: 品类ID（默认为3，即羽毛球鞋）
            max_pages: 最大爬取页数，None 表示不限制
            
        Returns:
            装备数据列表
        """
        category_name = CATEGORY_NAMES.get(category, f"品类{category}")
        print(f"\n{'='*60}")
        print(f"[开始] 爬取品类: {category_name} (ID: {category})")
        print(f"{'='*60}\n")

        all_data = []
        current_page = 1

        # 获取第一页，同时获取总页数
        items, total_pages = self._fetch_list_page(category, current_page)

        if max_pages:
            total_pages = min(total_pages, max_pages)

        print(f"[信息] 共 {total_pages} 页\n")

        # 爬取第一页的详情
        for item in items:
            data = self._fetch_detail_page(item, category)
            if data:
                all_data.append(data)

        # 爬取剩余页面
        while current_page < total_pages:
            current_page += 1
            print(f"\n[进度] 第 {current_page}/{total_pages} 页")

            items, _ = self._fetch_list_page(category, current_page)

            for item in items:
                data = self._fetch_detail_page(item, category)
                if data:
                    all_data.append(data)

            print(f"[进度] 已获取 {len(all_data)} 条数据")

        print(f"\n{'='*60}")
        print(f"[完成] 共爬取 {len(all_data)} 条{category_name}数据")
        print(f"{'='*60}\n")

        return all_data

    def save_csv(self, data: List[Dict], filename: str = None) -> str:
        """
        保存数据为CSV格式
        
        Args:
            data: 装备数据列表
            filename: 文件名，默认为 equipment_data.csv
            
        Returns:
            保存的文件路径
        """
        if not filename:
            filename = "equipment_data.csv"

        filepath = os.path.join(self.output_dir, filename)

        if not data:
            print("[警告] 没有数据可保存")
            return filepath

        # 获取所有字段名
        fieldnames = list(data[0].keys())

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

        print(f"[保存] CSV 文件: {filepath}")
        return filepath

    def save_json(self, data: List[Dict], filename: str = None) -> str:
        """
        保存数据为JSON格式
        
        Args:
            data: 装备数据列表
            filename: 文件名，默认为 equipment_data.json
            
        Returns:
            保存的文件路径
        """
        if not filename:
            filename = "equipment_data.json"

        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"[保存] JSON 文件: {filepath}")
        return filepath
