# 中羽在线装备评价数据爬虫

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 项目简介

`badmintoncn-scraper` 是一个用于抓取 [中羽在线](https://www.badmintoncn.com/) 装备评价数据的爬虫工具。可以自动爬取各品类羽毛球装备的评分、评价分布、价格等数据，并导出为 CSV 或 JSON 格式供分析使用。

## 功能特点

- 🔐 **自动验证码求解** — 自动识别并回答中羽在线的数学题、常识题、字母题等验证问题
- 🏸 **全品类爬取** — 支持爬取 9 大装备品类：羽毛球拍、羽毛球鞋、运动包、球拍线、羽毛球、运动服饰、手胶、运动配件、器材设备
- 📊 **多种输出格式** — 支持 CSV 和 JSON 两种输出格式
- 📈 **实时进度显示** — 实时显示爬取进度和统计信息
- 🔄 **自动重试机制** — 网络异常时自动重试，确保数据完整性
- 🏷️ **品牌智能解析** — 自动从装备名称中提取品牌信息

## 数据字段说明

| 字段名 | 说明 | 示例 |
|--------|------|------|
| `name` | 装备名称 | C90HP |
| `brand` | 品牌 | 威克多 |
| `category` | 所属品类 | 羽毛球鞋 |
| `category_id` | 品类 ID | 3 |
| `total_score` | 中羽评分（满分10） | 9.3 |
| `total_reviews` | 评价总数 | 640 |
| `star_5_pct` | 5星评价占比 | 74 |
| `star_4_pct` | 4星评价占比 | 19.3 |
| `star_3_pct` | 3星评价占比 | 4.6 |
| `star_2_pct` | 2星评价占比 | 0.8 |
| `star_1_pct` | 1星评价占比 | 1.3 |
| `min_price` | 最低在售价（元） | 246 |
| `avg_price` | 平均在售价（元） | 634 |
| `url` | 详情页链接 | https://... |

> **注意**: 星级数据（star_1 ~ star_5）为**百分比**，非评价人数。部分冷门装备可能没有评价数据。

## 快速开始

### 环境要求

- Python 3.8+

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

# 限制爬取页数（用于测试）
python main.py --max-pages 5
```

## 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--category` | `-c` | 装备品类名称 | 羽毛球鞋 |
| `--output` | `-o` | 输出目录 | output |
| `--delay` | `-d` | 最小请求延迟（秒） | 0.5 |
| `--max-pages` | `-m` | 最大爬取页数 | 无限制 |

### 支持的品类

| 品类 | 说明 |
|------|------|
| 羽毛球拍 | 各品牌球拍 |
| 运动包 | 球包、背包 |
| 羽毛球鞋 | 各品牌球鞋 |
| 球拍线 | 各品牌拍线 |
| 羽毛球 | 训练/比赛用球 |
| 运动服饰 | 球衣、球裤 |
| 手胶 | 皮胶、毛巾胶等 |
| 运动配件 | 球袜、护具等 |
| 器材设备 | 球网、地胶等 |

## 输出示例

```csv
name,brand,category,total_score,total_reviews,star_5_pct,star_4_pct,star_3_pct,star_2_pct,star_1_pct,min_price,avg_price,url
P9200TTY,威克多,羽毛球鞋,9.3,640,74,19.3,4.6,0.8,1.3,246,634,https://www.badmintoncn.com/cbo_eq/view.php?eid=16611
CS-10,李宁,羽毛球鞋,9.1,22,63.6,27.3,9.1,0,0,209,294,https://www.badmintoncn.com/cbo_eq/view.php?eid=17691
```

## 已知限制

- **请求频率限制** — 请合理设置请求延迟，避免对服务器造成过大压力（建议 delay ≥ 0.5s）
- **部分装备无评价** — 约 80% 的装备暂无用户评价，相关评分会为空
- **评分为百分比** — 星级评价（star_1 ~ star_5）为百分比值，网站不提供各星段的具体人数
- **页面结构变化** — 如网站更新页面结构，可能需要更新解析逻辑
- **验证码题型** — 验证码题型可能随网站更新而变化，届时需更新求解器

## 项目结构

```
badmintoncn-scraper/
├── main.py                 # 命令行入口
├── pyproject.toml          # 项目构建配置
├── requirements.txt        # Python 依赖
├── README.md               # 项目文档
├── CHANGELOG.md            # 更新日志
├── LICENSE                 # MIT 许可证
├── .gitignore              # Git 忽略规则
├── output/                 # 数据输出目录
│   └── .gitkeep
└── scraper/                # 核心模块
    ├── __init__.py          # 版本信息
    ├── cli.py               # 包入口（pip install 后可用 badmintoncn 命令）
    ├── categories.py        # 品类常量和URL配置
    ├── verifier.py          # 验证码求解模块
    ├── parser.py            # HTML 解析模块
    └── scraper.py           # 主爬虫类
```

## 贡献指南

欢迎贡献代码！请遵循以下流程：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/新功能`)
3. 提交更改 (`git commit -m '添加新功能'`)
4. 推送到分支 (`git push origin feature/新功能`)
5. 创建 Pull Request

### 代码规范

- Python 3.8+ 语法
- 遵循 PEP 8 编码规范
- 中文注释和文档字符串
- 提交前确保代码通过基本测试

## 免责声明

⚠️ **本项目仅供学习和研究使用。**

- 使用本工具前请仔细阅读并遵守 [中羽在线服务条款](https://www.badmintoncn.com/)
- 请合理控制爬取频率，避免对目标网站造成过大负担
- 爬取的数据仅供个人学习研究，请勿用于商业用途
- 使用者需自行承担因使用本工具而产生的一切风险和法律责任
- 如有侵权，请联系删除

## 许可证

本项目采用 [MIT 许可证](LICENSE) 开源。

---

<p align="center">
  <sub>Made with ❤️ for the badminton community</sub>
</p>
