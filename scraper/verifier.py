"""
验证码求解模块
自动识别并回答中羽在线的各类验证问题
"""

import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .categories import BASE_URL


# 常见的中文字母映射（用于字母题）
LETTER_MAP = {
    "A": "A", "B": "B", "C": "C", "D": "D", "E": "E",
    "F": "F", "G": "G", "H": "H", "I": "I", "J": "J",
    "K": "K", "L": "L", "M": "M", "N": "N", "O": "O",
    "P": "P", "Q": "Q", "R": "R", "S": "S", "T": "T",
    "U": "U", "V": "V", "W": "W", "X": "X", "Y": "Y",
    "Z": "Z",
}


def solve_math_question(question: str) -> Optional[str]:
    """
    求解数学运算题
    示例: "3 + 5 = ?" -> "8"
    示例: "12 - 4 = ?" -> "8"
    示例: "3 × 5 = ?" -> "15"
    """
    # 移除空格
    q = question.strip()

    # 尝试匹配: 数字 运算符 数字
    # 支持 +, -, ×, *, ÷, /
    patterns = [
        r'(\d+)\s*([+\-×\*÷/])\s*(\d+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, q)
        if match:
            a = int(match.group(1))
            op = match.group(2)
            b = int(match.group(3))

            if op in ('+', '加'):
                return str(a + b)
            elif op in ('-', '减'):
                return str(a - b)
            elif op in ('×', '*', '乘'):
                return str(a * b)
            elif op in ('÷', '/', '除'):
                if b == 0:
                    return None
                return str(a // b)

    return None


def solve_shuttlecock_question(question: str) -> Optional[str]:
    """
    求解羽毛球数量题
    示例: "图片中有几个羽毛球？" -> "3"
    通过分析HTML中的羽毛球图标数量来判断
    """
    # 这类问题需要分析页面中的羽毛球图片元素
    # 返回 None 表示需要在解析时额外处理
    return None


def solve_letter_question(question: str) -> Optional[str]:
    """
    求解字母题
    示例: "请输入大写字母A" -> "A"
    """
    # 匹配 "请输入大写字母X" 或 "请输入字母X" 的模式
    match = re.search(r'请.*输入.*字母\s*([A-Za-z])', question)
    if match:
        return match.group(1).upper()

    # 匹配直接出现的字母
    match = re.search(r'[A-Z]', question)
    if match:
        return match.group(0)

    return None


def solve_question(question: str) -> Optional[str]:
    """
    智能求解验证问题
    
    根据问题内容自动选择合适的求解策略：
    1. 数学运算题
    2. 字母题
    3. 羽毛球数量题（需额外处理）
    
    Args:
        question: 验证问题文本
        
    Returns:
        答案字符串，无法求解时返回 None
    """
    if not question:
        return None

    q = question.strip()

    # 1. 尝试数学运算
    if any(op in q for op in ('+', '-', '×', '*', '÷', '/', '加', '减', '乘', '除', '等于', '=?', '= ?')):
        result = solve_math_question(q)
        if result is not None:
            return result

    # 2. 尝试字母题
    if '字母' in q or re.search(r'[A-Z]', q):
        result = solve_letter_question(q)
        if result is not None:
            return result

    # 3. 尝试从问题中直接提取数字答案
    if '?' in q or '？' in q:
        # 可能是简单的 "X = ?" 形式
        match = re.search(r'(\d+)\s*[=＝]\s*[?？]', q)
        if match:
            return match.group(1)

    return None


def verify_session(session: requests.Session, url: str = None) -> bool:
    """
    验证会话是否需要验证码，并尝试自动解决
    
    Args:
        session: requests.Session 对象
        url: 验证页面URL，默认为中羽在线首页
        
    Returns:
        True 表示验证成功或无需验证，False 表示验证失败
    """
    if url is None:
        url = BASE_URL

    try:
        resp = session.get(url, timeout=15)
        resp.encoding = 'utf-8'

        # 检查是否包含验证码表单
        if '验证' not in resp.text and 'verification' not in resp.text.lower():
            return True

        soup = BeautifulSoup(resp.text, 'lxml')

        # 查找验证问题
        # 常见的验证问题在特定的 div 或 label 中
        question_elem = (
            soup.find('div', class_=re.compile(r'verify|check|question', re.I)) or
            soup.find('label', string=re.compile(r'[?？]')) or
            soup.find('span', string=re.compile(r'[?？]'))
        )

        if not question_elem:
            # 尝试查找包含问号的文本
            for text in soup.stripped_strings:
                if '?' in text or '？' in text:
                    question = text
                    break
            else:
                return True  # 没有找到验证问题，视为通过
        else:
            question = question_elem.get_text(strip=True)

        # 求解问题
        answer = solve_question(question)
        if answer is None:
            print(f"[验证] 无法自动求解问题: {question}")
            return False

        print(f"[验证] 问题: {question} -> 答案: {answer}")

        # 提交验证答案
        form = soup.find('form')
        if form:
            action = form.get('action', '')
            if action and not action.startswith('http'):
                action = BASE_URL + '/' + action.lstrip('/')

            # 查找输入字段名
            input_field = form.find('input', {'type': 'text'})
            field_name = input_field.get('name', 'answer') if input_field else 'answer'

            data = {field_name: answer}

            # 提取其他隐藏字段
            for hidden in form.find_all('input', {'type': 'hidden'}):
                name = hidden.get('name')
                value = hidden.get('value', '')
                if name:
                    data[name] = value

            resp = session.post(action, data=data, timeout=15)
            return resp.status_code == 200

        return True

    except Exception as e:
        print(f"[验证] 验证过程出错: {e}")
        return False


def extract_verification_from_html(html: str) -> Optional[tuple]:
    """
    从HTML中提取验证问题和表单信息
    
    Args:
        html: 页面HTML内容
        
    Returns:
        (question, form_action, field_name) 元组，无验证则返回 None
    """
    soup = BeautifulSoup(html, 'lxml')

    # 查找验证相关元素
    question = None

    # 常见模式：包含 "?" 或 "？" 的文本
    for elem in soup.find_all(['div', 'span', 'label', 'p', 'td']):
        text = elem.get_text(strip=True)
        if ('?' in text or '？' in text) and len(text) < 200:
            question = text
            break

    if not question:
        return None

    # 查找表单
    form = soup.find('form')
    if not form:
        return question, None, 'answer'

    action = form.get('action', '')
    if action and not action.startswith('http'):
        action = BASE_URL + '/' + action.lstrip('/')

    input_field = form.find('input', {'type': 'text'})
    field_name = input_field.get('name', 'answer') if input_field else 'answer'

    return question, action, field_name
