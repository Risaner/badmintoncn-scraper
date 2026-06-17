"""
爬虫配置：URL、选择器、请求参数
"""

BASE_URL = "https://www.badmintoncn.com"

# 装备评价板块 URL 模板
# 请根据实际论坛版块 URL 调整
CATEGORY_URLS = {
    "racket": f"{BASE_URL}/forum-45-1.html",      # 球拍区
    "shoes": f"{BASE_URL}/forum-46-1.html",        # 球鞋区
    "strings": f"{BASE_URL}/forum-47-1.html",      # 球线区
    "grip": f"{BASE_URL}/forum-48-1.html",         # 手胶区
}

# 请求头
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

# 请求间隔（秒）
REQUEST_DELAY = 2.0

# 每页帖子数
POSTS_PER_PAGE = 30
