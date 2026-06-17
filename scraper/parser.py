"""
页面解析器
"""

import re
import logging
from bs4 import BeautifulSoup

from .utils import clean_text

logger = logging.getLogger(__name__)


def parse_post_list(html):
    """
    解析帖子列表页面，返回帖子链接和标题列表

    Returns:
        list[dict]: [{"title": ..., "url": ...}, ...]
    """
    soup = BeautifulSoup(html, "lxml")
    posts = []

    # 中羽在线论坛帖子列表选择器（Discuz! 论坛典型结构）
    # 请根据实际页面结构调整
    thread_items = soup.select("tbody[id^='normalthread_']")

    for item in thread_items:
        try:
            title_tag = item.select_one("th a.s.xst")
            if not title_tag:
                title_tag = item.select_one("th a[href*='thread-']")

            if title_tag:
                title = clean_text(title_tag.get_text())
                url = title_tag.get("href", "")
                # 确保是完整 URL
                if url and not url.startswith("http"):
                    url = f"https://www.badmintoncn.com/{url.lstrip('/')}"
                posts.append({"title": title, "url": url})
        except Exception as e:
            logger.warning(f"解析帖子项失败: {e}")
            continue

    logger.info(f"解析到 {len(posts)} 个帖子")
    return posts


def parse_post_detail(html):
    """
    解析帖子详情页，提取评价信息

    Returns:
        dict: 包含 title, author, content, date, equipment 等字段
    """
    soup = BeautifulSoup(html, "lxml")
    result = {
        "title": "",
        "author": "",
        "date": "",
        "content": "",
        "equipment_name": "",
        "category": "",
        "views": "",
        "replies": "",
    }

    try:
        # 标题
        title_tag = soup.select_one("#thread_subject") or soup.select_one("h1.ts")
        if title_tag:
            result["title"] = clean_text(title_tag.get_text())

        # 帖子内容（楼主）
        post_content = soup.select_one(".t_f")
        if post_content:
            result["content"] = clean_text(post_content.get_text())

        # 作者
        author_tag = soup.select_one(".authi .xw1") or soup.select_one(".postinfo .xw1")
        if author_tag:
            result["author"] = clean_text(author_tag.get_text())

        # 发帖时间
        date_tag = soup.select_one(".authi em")
        if date_tag:
            result["date"] = clean_text(date_tag.get_text())

    except Exception as e:
        logger.warning(f"解析帖子详情失败: {e}")

    return result


def parse_next_page_url(html, current_page_url):
    """
    获取下一页 URL，如果不存在则返回 None
    """
    soup = BeautifulSoup(html, "lxml")
    next_tag = soup.select_one("a.nxt")
    if next_tag:
        url = next_tag.get("href", "")
        if url and not url.startswith("http"):
            url = f"https://www.badmintoncn.com/{url.lstrip('/')}"
        return url
    return None
