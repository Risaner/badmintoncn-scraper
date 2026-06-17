"""
工具函数
"""

import time
import logging
import re

logger = logging.getLogger(__name__)


def setup_logging(level=logging.INFO):
    """配置日志"""
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def safe_request(session, url, delay=2.0, max_retries=3, **kwargs):
    """
    带重试和延迟的安全请求
    """
    for attempt in range(1, max_retries + 1):
        try:
            time.sleep(delay)
            response = session.get(url, **kwargs)
            response.raise_for_status()
            return response
        except Exception as e:
            logger.warning(f"请求失败 (尝试 {attempt}/{max_retries}): {url} - {e}")
            if attempt == max_retries:
                logger.error(f"最终请求失败: {url}")
                return None
    return None


def clean_text(text):
    """清理文本：去除多余空白"""
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()
