"""
HTML 解析模块
解析中羽在线装备列表页和详情页的HTML内容
"""

import re
from typing import List, Dict, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .categories import BASE_URL, CATEGORY_NAMES


def parse_list_page(html: str) -> List[Dict]:
    """
    解析装备列表页，提取装备链接和名称
    
    Args:
        html: 列表页HTML内容
        
    Returns:
        装备信息列表，每项包含 url 和 name 字段
    """
    soup = BeautifulSoup(html, 'lxml')
    items = []

    # 查找装备列表项
    # 中羽在线装备列表通常在特定的容器中
    equipment_links = soup.find_all('a', href=re.compile(r'/equip/\d+\.html'))

    seen_urls = set()
    for link in equipment_links:
        href = link.get('href', '')
        if not href:
            continue

        # 构建完整URL
        url = urljoin(BASE_URL, href)

        # 去重
        if url in seen_urls:
            continue
        seen_urls.add(url)

        # 获取装备名称
        name = link.get_text(strip=True)

        # 如果链接文本为空，尝试从图片alt获取
        if not name:
            img = link.find('img')
            if img:
                name = img.get('alt', '').strip()

        if name and url:
            items.append({
                'url': url,
                'name': name,
            })

    return items


def extract_brand_from_name(name: str) -> str:
    """
    从装备名称中提取品牌信息
    
    中羽在线的装备名称格式通常是 "品牌\n型号" 或 "品牌 型号"
    例如: "威克多\nC90HP" -> "威克多"
         "尤尼克斯 弓剑11" -> "尤尼克斯"
    
    Args:
        name: 装备名称
        
    Returns:
        品牌名称，无法识别时返回空字符串
    """
    if not name:
        return ""

    # 已知品牌列表
    known_brands = [
        "尤尼克斯", "YONEX", "yonex",
        "威克多", "VICTOR", "victor", "胜利",
        "李宁", "LINING", "lining",
        "亚狮龙", "RSL",
        "凯胜", "KASON", "kason",
        "川崎", "KAWASAKI", "kawasaki",
        "索牌", "SOTX",
        "波力", "BONNY", "bonny",
        "佛雷斯", "FLEX",
        "红双喜", "DHS",
        "金雀", "GOSEN", "gosen",
        "美津浓", "MIZUNO", "mizuno",
        "阿迪达斯", "adidas", "ADIDAS",
        "耐克", "NIKE", "nike",
        "迪卡侬", "DECATHLON",
        "薰风", "KUMPOO", "kumpoo",
        "超牌", "CHAOPAI",
        "奥立弗", "OLIVER",
        "王子", "PRINCE", "prince",
        "邓禄普", "DUNLOP", "dunlop",
        "海德", "HEAD",
        "泰迪", "TACTIC",
        "朗宁", "LANGNING",
        "羽福来", "YUFULAI",
    ]

    # 按名称长度降序排列，优先匹配长品牌名
    known_brands.sort(key=len, reverse=True)

    # 在名称中查找品牌
    name_clean = name.replace('\n', ' ').replace('\r', ' ').strip()
    for brand in known_brands:
        if name_clean.upper().startswith(brand.upper()):
            return brand
        # 也检查品牌名在名称中的位置
        if brand.upper() in name_clean.upper():
            return brand

    # 尝试用换行符或空格分割，取第一部分作为品牌
    parts = re.split(r'[\n\r\t]+', name)
    if len(parts) > 1:
        first_part = parts[0].strip()
        if first_part and len(first_part) <= 20:  # 品牌名通常不长
            return first_part

    return ""


def parse_detail_page(html: str, url: str) -> Dict:
    """
    解析装备详情页，提取所有评价数据
    
    Args:
        html: 详情页HTML内容
        url: 详情页URL
        
    Returns:
        包含所有数据字段的字典
    """
    soup = BeautifulSoup(html, 'lxml')

    result = {
        'name': '',
        'brand': '',
        'category': '',
        'category_id': '',
        'url': url,
        'image_url': '',
        'overall_score': '',
        'control_score': '',
        'comfort_score': '',
        'appearance_score': '',
        'durability_score': '',
        'cost_performance': '',
        'review_count': '',
        'star_5': '',
        'star_4': '',
        'star_3': '',
        'star_2': '',
        'star_1': '',
        'price': '',
        'description': '',
    }

    # 解析装备名称
    title_elem = soup.find('h1') or soup.find('title')
    if title_elem:
        result['name'] = title_elem.get_text(strip=True)

    # 解析品牌
    brand_elem = soup.find('a', href=re.compile(r'brand|品牌'))
    if brand_elem:
        result['brand'] = brand_elem.get_text(strip=True)
    elif result['name']:
        result['brand'] = extract_brand_from_name(result['name'])

    # 解析图片
    img_elem = soup.find('img', class_=re.compile(r'equip|product|main', re.I))
    if img_elem:
        result['image_url'] = urljoin(url, img_elem.get('src', ''))

    # 解析价格
    price_elem = soup.find(string=re.compile(r'[¥￥]\s*\d+'))
    if price_elem:
        match = re.search(r'[¥￥]\s*(\d+(?:\.\d+)?)', price_elem)
        if match:
            result['price'] = f"¥{match.group(1)}"

    # 解析评分
    # 综合评分
    overall = soup.find(string=re.compile(r'综合评分|总分'))
    if overall:
        parent = overall.find_parent()
        if parent:
            score = parent.find(string=re.compile(r'\d+\.?\d*'))
            if score:
                try:
                    result['overall_score'] = float(re.search(r'\d+\.?\d*', score).group())
                except (AttributeError, ValueError):
                    pass

    # 解析各项评分
    score_mapping = {
        '控制': 'control_score',
        '舒适': 'comfort_score',
        '外观': 'appearance_score',
        '耐用': 'durability_score',
        '性价比': 'cost_performance',
    }

    for keyword, field in score_mapping.items():
        score_elem = soup.find(string=re.compile(keyword))
        if score_elem:
            parent = score_elem.find_parent()
            if parent:
                score_text = parent.get_text()
                match = re.search(r'(\d+\.?\d*)', score_text)
                if match:
                    try:
                        result[field] = float(match.group(1))
                    except ValueError:
                        pass

    # 解析评价人数
    review_elem = soup.find(string=re.compile(r'\d+\s*人.*评|评价.*\d+'))
    if review_elem:
        match = re.search(r'(\d+)', review_elem)
        if match:
            result['review_count'] = int(match.group(1))

    # 解析星级分布
    star_keywords = {
        5: ['5星', '五星', 'very_good', 'excellent'],
        4: ['4星', '四星', 'good'],
        3: ['3星', '三星', 'average', 'normal'],
        2: ['2星', '二星', 'bad', 'poor'],
        1: ['1星', '一星', 'very_bad', 'terrible'],
    }

    for star, keywords in star_keywords.items():
        for keyword in keywords:
            elem = soup.find(string=re.compile(keyword))
            if elem:
                parent = elem.find_parent()
                if parent:
                    text = parent.get_text()
                    match = re.search(r'(\d+\.?\d*)\s*%', text)
                    if match:
                        result[f'star_{star}'] = float(match.group(1))
                        break

    # 解析描述
    desc_elem = soup.find('div', class_=re.compile(r'desc|intro|detail', re.I))
    if desc_elem:
        result['description'] = desc_elem.get_text(strip=True)[:500]  # 限制长度

    # 从URL推断品类信息
    cat_match = re.search(r'class=(\d+)', url)
    if cat_match:
        cat_id = int(cat_match.group(1))
        result['category_id'] = cat_id
        result['category'] = CATEGORY_NAMES.get(cat_id, '')

    return result


def get_total_pages(html: str) -> int:
    """
    获取列表页的总页数
    
    Args:
        html: 列表页HTML内容
        
    Returns:
        总页数，默认返回1
    """
    soup = BeautifulSoup(html, 'lxml')

    # 查找分页信息
    # 常见模式: "共 XX 页" 或页码列表
    page_info = soup.find(string=re.compile(r'共\s*\d+\s*页'))
    if page_info:
        match = re.search(r'共\s*(\d+)\s*页', page_info)
        if match:
            return int(match.group(1))

    # 查找页码链接
    page_links = soup.find_all('a', href=re.compile(r'page=\d+'))
    if page_links:
        max_page = 1
        for link in page_links:
            href = link.get('href', '')
            match = re.search(r'page=(\d+)', href)
            if match:
                page_num = int(match.group(1))
                if page_num > max_page:
                    max_page = page_num
        return max_page

    # 查找 "末页" 链接
    last_page = soup.find('a', string=re.compile(r'末页|最后'))
    if last_page:
        href = last_page.get('href', '')
        match = re.search(r'page=(\d+)', href)
        if match:
            return int(match.group(1))

    return 1
