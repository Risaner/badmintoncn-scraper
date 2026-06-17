"""
验证码求解模块
自动识别并回答中羽在线的各类验证问题

中羽在线验证码机制:
1. GET 请求页面 → 返回 GBK 编码的验证页
2. 验证页包含数学题/常识题/字母题 + 隐藏字段 ak
3. POST 到 /cbo_function.php?action=clickcookie 提交答案
4. 回答正确后设置 cookie，后续请求免验证
"""

import re
import time
from typing import Optional

import requests

from .categories import BASE_URL, VERIFY_URL


def solve_question(question: str) -> Optional[str]:
    """
    智能求解验证问题

    支持的题型:
    - 数学运算: "21+3=？", "90-13=？", "6×7=？"
    - 羽毛球常识: "羽毛球有几根毛？" → 16
    - 大小写转换: "ZYZX小写怎么写？" → zyzx
    - 字母推理: "DEF前3个大写字母是哪3个？" → ABC

    Args:
        question: 验证问题文本

    Returns:
        答案字符串，无法求解时返回 None
    """
    if not question:
        return None

    q = question.strip()

    # 1. 数学运算: X+Y=?
    m = re.search(r'(\d+)\s*[+＋]\s*(\d+)', q)
    if m:
        return str(int(m.group(1)) + int(m.group(2)))

    # 数学运算: X-Y=?
    m = re.search(r'(\d+)\s*[-－]\s*(\d+)', q)
    if m:
        return str(int(m.group(1)) - int(m.group(2)))

    # 数学运算: X×Y=? 或 X*Y=?
    m = re.search(r'(\d+)\s*[×*]\s*(\d+)', q)
    if m:
        return str(int(m.group(1)) * int(m.group(2)))

    # 2. 羽毛球常识题
    if '毛' in q and '球' in q:
        return '16'

    # 3. 大小写转换: "XYZ小写怎么写？"
    if '小写' in q:
        letters = re.findall(r'[A-Z]', q)
        if letters:
            return ''.join(letters).lower()

    # 4. 字母推理: "DEF前3个大写字母" → ABC
    if '前' in q and '大写' in q:
        n_match = re.search(r'前(\d+)个', q)
        n = int(n_match.group(1)) if n_match else 3
        letters = re.findall(r'[A-Z]+', q)
        if letters:
            mentioned = letters[0]
            start = ord(mentioned[0]) - n
            return ''.join(chr(start + i) for i in range(n))

    # 5. 直接问大写字母
    if '大写' in q:
        letters = re.findall(r'[A-Z]+', q)
        if letters:
            return letters[0]

    return None


def verify_session(session: requests.Session, url: str = None) -> bool:
    """
    验证会话是否需要验证码，并尝试自动解决

    Args:
        session: requests.Session 对象（会自动保持 cookie）
        url: 要访问的页面URL

    Returns:
        True 表示验证成功或无需验证，False 表示验证失败
    """
    if url is None:
        url = f'{BASE_URL}/cbo_eq/list.php?class=3'

    try:
        resp = session.get(url, timeout=15)
        html = resp.content.decode('gbk', errors='replace')

        # 检查是否需要验证
        if 'clickcookie' not in html:
            return True

        # 提取 ak 和问题
        ak_match = re.search(r'name="ak"\s+value="(\d+)"', html)
        q_match = re.search(r'问题[：:](.+?)<input', html)

        if not q_match:
            print("[验证] 无法解析验证问题")
            return False

        question = q_match.group(1).strip()
        ak_val = ak_match.group(1) if ak_match else ''

        # 求解
        answer = solve_question(question)
        if not answer:
            print(f"[验证] 无法自动求解: {question}")
            return False

        print(f"  [验证] {question} → {answer}")

        # 提交答案
        resp2 = session.post(
            VERIFY_URL,
            data={'a': answer, 'ak': ak_val, 'referer': ''},
            timeout=10,
        )
        resp_text = resp2.content.decode('gbk', errors='replace')

        if '回答正确' in resp_text:
            time.sleep(1)
            return True
        else:
            print(f"  [验证] 回答错误")
            return False

    except Exception as e:
        print(f"[验证] 验证过程出错: {e}")
        return False


def fetch_page(session: requests.Session, url: str, max_retries: int = 3) -> Optional[str]:
    """
    获取页面内容，自动处理验证和重试

    Args:
        session: requests.Session 对象
        url: 目标页面URL
        max_retries: 最大重试次数

    Returns:
        页面HTML内容（UTF-8字符串），失败返回 None
    """
    for attempt in range(max_retries):
        try:
            resp = session.get(url, timeout=15)
            html = resp.content.decode('gbk', errors='replace')

            if 'clickcookie' not in html:
                return html

            # 需要验证
            ok = verify_session(session, url)
            if ok:
                # 验证后重新请求
                resp2 = session.get(url, timeout=15)
                html2 = resp2.content.decode('gbk', errors='replace')
                if 'clickcookie' not in html2:
                    return html2

        except Exception as e:
            print(f"  [!] 请求失败 (重试{attempt + 1}): {e}")
            time.sleep(2)

    return None
