# 装备品类常量定义
# 中羽在线装备分类ID映射

# 品类名称 -> 分类ID 映射
CATEGORIES = {
    "羽毛球拍": 1,
    "运动包": 2,
    "羽毛球鞋": 3,
    "球拍线": 4,
    "羽毛球": 5,
    "运动服饰": 6,
    "手胶": 7,
    "运动配件": 8,
    "器材设备": 9,
}

# 分类ID -> 品类名称 反向映射
CATEGORY_NAMES = {v: k for k, v in CATEGORIES.items()}

# 品类列表（用于 argparse choices）
CATEGORY_LIST = list(CATEGORIES.keys())

# 基础URL
BASE_URL = "https://www.badmintoncn.com"

# 装备列表页URL
EQUIPMENT_LIST_URL = BASE_URL + "/cbo_eq/list.php"

# 验证接口URL
VERIFY_URL = BASE_URL + "/cbo_function.php?action=clickcookie"
