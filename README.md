# 中羽在线装备评价数据爬虫

从 [中羽在线](https://www.badmintoncn.com) 论坛抓取羽毛球装备用户评价数据，用于分析和研究。

## 功能特性

- 抓取中羽在线论坛的装备评价帖子
- 提取评价标题、内容、作者、时间、评分等信息
- 支持多种装备类别（球拍、球鞋、球线、手胶等）
- 数据导出为 CSV / JSON 格式
- 支持增量抓取与断点续传

## 项目结构

```
badmintoncn-scraper/
├── README.md            # 项目说明
├── requirements.txt     # Python 依赖
├── scraper/
│   ├── __init__.py      # 包初始化
│   ├── main.py          # 主入口脚本
│   ├── spider.py        # 爬虫核心逻辑
│   ├── parser.py        # 页面解析器
│   ├── config.py        # 配置（URL、选择器等）
│   └── utils.py         # 工具函数
└── output/              # 抓取数据输出目录
```

## 使用方法

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行爬虫

```bash
python -m scraper.main
```

### 命令行参数

```bash
# 抓取指定类别的装备评价
python -m scraper.main --category racket --pages 10

# 指定输出格式
python -m scraper.main --format csv --output output/racket_reviews.csv
```

## 注意事项

- 请遵守中羽在线的 robots.txt 规则
- 建议设置合理的抓取间隔，避免对服务器造成过大压力
- 本项目仅供学习研究使用
