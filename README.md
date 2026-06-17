# 中羽在线装备评价数据爬虫

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 项目简介

`badmintoncn-scraper` 是一个用于抓取 [中羽在线](https://www.badmintoncn.com/) 装备评价数据的爬虫工具。该工具可以自动爬取中羽在线各品类羽毛球装备的评价信息，包括评分、评价人数、品牌、价格等数据，并导出为 CSV 或 JSON 格式供分析使用。

## 功能特点

- 🔐 **自动验证码求解** — 自动识别并回答中羽在线的数学题、羽毛球数量题、字母题等验证问题
- 🏸 **全品类爬取** — 支持爬取9大装备品类：羽毛球拍、羽毛球鞋、运动包、球拍线、羽毛球、运动服饰、手胶、运动配件、器材设备
- 📊 **多种输出格式** — 支持 CSV 和 JSON 两种输出格式
- 📈 **进度显示** — 实时显示爬取进度和统计信息
- 🔄 **自动重试机制** — 网络异常时自动重试，确保数据完整性
- 📝 **品牌智能解析** — 自动从装备名称中提取品牌信息

## 数据字段说明

| 字段名 | 说明 | 示例 |
|--------|------|------|
| `name` | 装备名称 | 胜利 C90HP |
| `brand` | 品牌 | 胜利/威克多 |
| `category` | 所属品类 | 羽毛球鞋 |
| `category_id` | 品类ID | 3 |
| `url` | 详情页链接 | https://www.badmintoncn.com/... |
| `image_url` | 图片链接 | https://... |
| `overall_score` | 综合评分 | 8.5 |
| `control_score` | 控制性评分 | 8.2 |
| `comfort_score` | 舒适性评分 | 8.7 |
| `appearance_score` | 外观评分 | 9.0 |
| `durability_score` | 耐用性评分 | 7.8 |
| `cost_performance` | 性价比评分 | 8.0 |
| `review_count` | 评价人数 | 156 |
| `star_5` | 5星评价百分比 | 65.3 |
| `star_4` | 4星评价百分比 | 20.1 |
| `star_3` | 3星评价百分比 | 8.5 |
| `star_2` | 2星评价百分比 | 3.8 |
| `star_1` | 1星评价百分比 | 2.3 |
| `price` | 参考价格 | ¥1280 |
| `description` | 装备描述/简介 | ... |

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行爬虫

```bash
# 默认爬取羽毛球鞋品类
python main.py

# 指定品类
python main.py --category 羽毛球拍

# 指定输出目录和请求延迟
python main.py --category 球拍线 --output data --delay 1.0

# 限制爬取页数
python main.py --category 羽毛球 --max-pages 5
```

## 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--category` | `-c` | 装备品类名称 | 羽毛球鞋 |
| `--output` | `-o` | 输出目录 | output |
| `--delay` | `-d` | 最小请求延迟（秒） | 0.5 |
| `--max-pages` | `-m` | 最大爬取页数 | 无限制 |

### 支持的品类

- 羽毛球拍
- 羽毛球鞋
- 运动包
- 球拍线
- 羽毛球
- 运动手胶
- 运动服饰
- 运动配件
- 器材设备

## 输出示例

CSV 输出示例：

```csv
name,brand,category,category_id,url,overall_score,control_score,comfort_score,appearance_score,durability_score,cost_performance,review_count,star_5,star_4,star_3,star_2,star_1,price,description
胜利 C90HP,胜利/威克多,羽毛球鞋,3,https://www.badmintoncn.com/equip/12345.html,8.5,8.2,8.7,9.0,7.8,8.0,156,65.3,20.1,8.5,3.8,2.3,¥1280,专业羽毛球鞋...
```

## 已知限制

- **请求频率限制** — 请合理设置请求延迟，避免对服务器造成过大压力（建议 delay >= 0.5s）
- **部分装备无评价** — 某些装备可能没有用户评价数据，相关评分会为空
- **评分为百分比** — 星级评价（star_1 到 star_5）为百分比值，非评价人数
- **页面结构变化** — 如网站更新页面结构，可能需要更新解析逻辑
- **验证码类型** — 验证码题型可能随网站更新而变化

## 项目结构

```
badmintoncn-scraper/
├── README.md                # 项目说明文档
├── LICENSE                  # MIT 开源许可证
├── requirements.txt         # Python 依赖
├── .gitignore              # Git 忽略文件
├── main.py                 # 主入口文件
├── output/                 # 数据输出目录
│   └── .gitkeep
└── scraper/
    ├── __init__.py         # 包初始化，版本信息
    ├── categories.py       # 品类常量定义
    ├── verifier.py         # 验证码求解模块
    ├── parser.py           # HTML 解析模块
    └── scraper.py          # 主爬虫类
```

## 贡献指南

欢迎贡献代码！请遵循以下流程：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/新功能`)
3. 提交更改 (`git commit -m '添加新功能'`)
4. 推送到分支 (`git push origin feature/新功能`)
5. 创建 Pull Request

### 代码规范

- 使用 Python 3.8+ 语法
- 遵循 PEP 8 编码规范
- 添加必要的中文注释和文档字符串
- 确保代码通过基本测试

## 免责声明

⚠️ **本项目仅供学习和研究使用。**

- 使用本工具前请仔细阅读并遵守 [中羽在线服务条款](https://www.badmintoncn.com/)
- 请合理控制爬取频率，避免对目标网站造成过大负担
- 爬取的数据仅供个人学习研究，请勿用于商业用途
- 使用者需自行承担因使用本工具而产生的一切风险和法律责任
- 如有侵权，请联系我们删除

## 许可证

本项目采用 [MIT 许可证](LICENSE) 开源。

![License](https://img.shields.io/badge/License-MIT-green.svg)

---

<p align="center">
  <sub>Made with ❤️ for the badminton community</sub>
</p>
