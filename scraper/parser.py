"""
HTML 解析模块
解析中羽在线装备列表页和详情页的HTML内容
"""

import re
from typing import List, Dict, Optional

from bs4 import BeautifulSoup

from .categories import BASE_URL, CATEGORY_NAMES


def extract_brand_from_name(name: str) -> str:
    """
    从装备名称中提取品牌信息

    中羽在线列表页的装备名称格式通常是 "品牌\\n型号"
    例如: "威克多\\nC90HP" -> "威克多"
         "尤尼克斯\\nSHB65Z3" -> "尤尼克斯"
    """
    if not name:
        return ""

    # 已知品牌列表（按长度降序，优先匹配长名称）
    known_brands = [
        "尤尼克斯", "YONEX",
        "威克多", "VICTOR", "胜利",
        "李宁", "LINING",
        "美津浓", "MIZUNO",
        "亚瑟士", "ASICS",
        "川崎", "KAWASAKI",
        "凯胜", "KASON",
        "薰风", "KUMPOO",
        "波力", "BONNY",
        "高神", "GOSEN",
        "迪卡侬", "DECATHLON",
        "阿迪达斯", "ADIDAS",
        "亚狮龙", "RSL",
        "索牌", "SOTX",
        "佛雷斯", "FLEX",
        "红双喜", "DHS",
        "奥立弗", "OLIVER",
        "富力特",
        "安踏",
        "欧击",
        "威臣",
        "泰昂",
        "蟹羽",
        "道特",
        "初应",
        "肯尼士",
        "百宝力",
        "伟士",
        "邓禄普", "DUNLOP",
        "威尔胜",
        "王子", "PRINCE",
        "鹰牌",
        "航宇",
        "速保",
        "聚将",
        "澳加林",
        "卡尔顿",
        "摩亚",
        "杜力臣",
        "雅拍",
        "阿尔法",
        "强力",
        "泰迪", "TACTIC",
        "燕子",
        "翰文",
        "群力",
        "羽福来",
        "威肯",
        "威羽斯",
        "第三局",
        "空对空",
        "艾迪宝",
        "成弓",
        "横空",
        "普纳",
        "金万利",
        "劲牌",
        "傲时威",
        "欧比",
        "骏邦",
        "傲仕",
        "华腾",
        "久奈司",
        "辉厉",
        "FZ",
        "一隼",
    ]

    # 清理名称中的换行和空白
    name_clean = name.replace('\n', ' ').replace('\r', ' ').strip()

    # 按长度降序匹配
    for brand in known_brands:
        if name_clean.upper().startswith(brand.upper()):
            return brand

    # 尝试用换行符分割，取第一部分
    parts = re.split(r'[\n\r\t]+', name)
    if len(parts) > 1:
        first_part = parts[0].strip()
        if first_part and len(first_part) <= 20:
            return first_part

    return ""


def parse_list_page(html: str) -> List[Dict]:
    """
    解析装备列表页，提取装备链接和名称

    中羽在线列表页使用 <a class="listName" href="/cbo_eq/view.php?eid=XXX">
    """
    soup = BeautifulSoup(html, 'lxml')
    items = []
    seen_urls = set()

    for a in soup.find_all('a', class_='listName'):
        href = a.get('href', '')
        if not href or 'view.php' not in href:
            continue

        full_url = BASE_URL + href if not href.startswith('http') else href
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        name = a.get_text(strip=True)
        brand = extract_brand_from_name(name)
        # 清理名称中的品牌前缀
        clean_name = name.replace('\n', ' ').replace('\r', ' ').strip()
        if brand and clean_name.upper().startswith(brand.upper()):
            clean_name = clean_name[len(brand):].strip()

        items.append({
            'url': full_url,
            'name': clean_name,
            'brand': brand,
        })

    return items


def parse_detail_page(html: str, url: str) -> Dict:
    """
    解析装备详情页，提取评分和价格数据

    关键选择器:
    - 名称: td.bigtitle
    - 评分: <span style="color:#f93;font-size:44px;">X.X</span>
    - 星级: class="graytext">XX.X%</td> (5★到1★顺序)
    - 评价数: 评 价 (XX)
    - 价格: span.redtext / span.pinfang
    """
    soup = BeautifulSoup(html, 'lxml')
    data = {
        'name': '',
        'brand': '',
        'total_score': '',
        'total_reviews': '',
        'star_5_pct': '',
        'star_4_pct': '',
        'star_3_pct': '',
        'star_2_pct': '',
        'star_1_pct': '',
        'min_price': '',
        'avg_price': '',
        'url': url,
    }

    # 名称 - td.bigtitle
    title_el = soup.find('td', class_='bigtitle')
    if title_el:
        data['name'] = title_el.get_text(strip=True)

    # 品牌 - 在 div.list 中找 "装备品牌"
    for div in soup.find_all('div', class_='list'):
        txt = div.get_text()
        brand_match = re.search(r'装备品牌\s*(.+?)(?:关|价|上|装|简)', txt)
        if brand_match:
            data['brand'] = brand_match.group(1).strip()
            break

    # 如果详情页没有品牌，尝试从页面标题推断
    if not data['brand']:
        title_tag = soup.find('title')
        if title_tag:
            title_text = title_tag.get_text()
            # 标题格式: "CS-10 ... 李宁Lining 中羽在线"
            for brand in ['尤尼克斯', '李宁', '威克多', '薰风', '波力', '亚瑟士',
                          '川崎', '凯胜', '美津浓', '高神', '迪卡侬', '阿迪达斯']:
                if brand in title_text:
                    data['brand'] = brand
                    break

    # 总评分 - <span style="color:#f93;font-size:44px;">X.X</span>
    score_match = re.search(
        r'color:#f93;font-size:44px[^>]*>([\d.]+)</span>', html
    )
    if score_match:
        data['total_score'] = score_match.group(1)

    # 各星段百分比 - class="graytext">XX.X%</td> (按5★到1★顺序)
    pct_matches = re.findall(r'class="graytext">([\d.]+)%</td>', html)
    if len(pct_matches) >= 5:
        data['star_5_pct'] = pct_matches[0]
        data['star_4_pct'] = pct_matches[1]
        data['star_3_pct'] = pct_matches[2]
        data['star_2_pct'] = pct_matches[3]
        data['star_1_pct'] = pct_matches[4]
    elif pct_matches:
        for i, pct in enumerate(pct_matches[:5]):
            data[f'star_{5 - i}_pct'] = pct

    # 评价总数 - "评 价 (XX)" 或 "评价(XX)"
    review_match = re.search(r'评\s*价\s*\((\d+)\)', html)
    if review_match:
        data['total_reviews'] = review_match.group(1)

    # 价格 - span.redtext (店铺售价) 和 span.pinfang (纯数字价格)
    prices = []
    for span in soup.find_all('span', class_='redtext'):
        pm = re.search(r'[￥¥]?\s*(\d+)', span.get_text())
        if pm:
            prices.append(int(pm.group(1)))

    for span in soup.find_all('span', class_='pinfang'):
        try:
            prices.append(int(span.get_text(strip=True)))
        except ValueError:
            pass

    if prices:
        data['min_price'] = min(prices)
        data['avg_price'] = round(sum(prices) / len(prices))

    return data


def get_total_pages(html: str) -> int:
    """
    获取列表页的总页数

    查找 page=XX 链接中的最大值
    """
    page_matches = re.findall(r'page=(\d+)', html)
    if page_matches:
        return max(int(p) for p in page_matches)

    total_match = re.search(r'共\s*(\d+)\s*页', html)
    if total_match:
        return int(total_match.group(1))

    return 1
