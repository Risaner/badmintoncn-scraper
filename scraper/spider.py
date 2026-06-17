"""
爬虫核心逻辑
"""

import logging
import requests

from .config import HEADERS, CATEGORY_URLS, REQUEST_DELAY
from .parser import parse_post_list, parse_post_detail, parse_next_page_url
from .utils import safe_request

logger = logging.getLogger(__name__)


class BadmintonCNSpider:
    """中羽在线装备评价爬虫"""

    def __init__(self, delay=None):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.delay = delay or REQUEST_DELAY

    def scrape_category(self, category, max_pages=5):
        """
        抓取某个装备类别的评价数据

        Args:
            category: 类别键名（如 "racket"）
            max_pages: 最大抓取页数

        Returns:
            list[dict]: 帖子详情列表
        """
        url = CATEGORY_URLS.get(category)
        if not url:
            logger.error(f"未知类别: {category}")
            return []

        logger.info(f"开始抓取类别 [{category}]，起始 URL: {url}")

        all_posts = []
        current_url = url
        page = 1

        while current_url and page <= max_pages:
            logger.info(f"抓取第 {page} 页: {current_url}")
            resp = safe_request(self.session, current_url, delay=self.delay)
            if not resp:
                break

            posts = parse_post_list(resp.text)
            logger.info(f"  发现 {len(posts)} 个帖子链接")

            for i, post_meta in enumerate(posts, 1):
                logger.info(f"  ({i}/{len(posts)}) 抓取: {post_meta['title']}")
                detail_resp = safe_request(self.session, post_meta["url"], delay=self.delay)
                if detail_resp:
                    detail = parse_post_detail(detail_resp.text)
                    detail["url"] = post_meta["url"]
                    all_posts.append(detail)

            # 翻页
            current_url = parse_next_page_url(resp.text, current_url)
            page += 1

        logger.info(f"类别 [{category}] 共抓取 {len(all_posts)} 条评价")
        return all_posts

    def close(self):
        self.session.close()
