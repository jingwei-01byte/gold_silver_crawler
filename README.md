# 黄金白银行情爬虫

一个用于爬取黄金、白银实时行情数据的 Python 爬虫程序，支持在云服务器上长期运行。

## ✨ 功能特点

- 🔄 **自动定时爬取** - 默认每分钟获取一次最新行情
- 📊 **多品种支持** - 国际金银、上海黄金交易所、T+D合约
- 💾 **数据持久化** - 支持 SQLite 和 MongoDB
- 📈 **数据统计** - 提供查询和分析工具
- ☁️ **云服务部署** - 完整的部署文档和系统服务配置
- 📝 **详细日志** - 记录所有操作和错误信息

## 🚀 快速开始

### 环境要求
- Python 3.7+
- pip

### 安装

```bash
# 克隆或下载项目
git clone https://github.com/yourname/gold-silver-crawler.git
cd gold-silver_crawler

# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或: venv\Scripts\activate.bat  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 运行

```bash
# 运行一次测试
python crawler.py --once

# 启动定时爬虫
python crawler.py
```

## 📁 项目结构

```
gold_silver_crawler/
├── crawler.py          # 主爬虫程序
├── config.py           # 配置文件
├── query_data.py       # 数据查询工具
├── requirements.txt    # Python依赖
├── start.sh            # Linux/Mac启动脚本
├── start.bat           # Windows启动脚本
├── crawler.service     # 系统服务配置
├── deploy_guide.md     # 详细部署指南
├── README.md           # 本文件
├── data/               # 数据目录
│   └── gold_silver_data.db     # SQLite数据库
└── logs/               # 日志目录
    └── crawler.log     # 运行日志
```

## 📊 支持的数据品种

| 代码 | 名称 | 市场 |
|-----|------|-----|
| XAUUSD | 国际黄金 | 伦敦金 |
| XAGUSD | 国际白银 | 伦敦银 |
| AU9999 | 黄金AU9999 | 上海黄金交易所 |
| AG9999 | 白银AG9999 | 上海黄金交易所 |
| AU_TD | 黄金T+D | 上海黄金交易所 |
| AG_TD | 白银T+D | 上海黄金交易所 |

## 🛠️ 数据查询

```bash
# 查看数据摘要
python query_data.py

# 查看特定品种历史数据
python query_data.py history XAUUSD 7

# 导出数据到CSV
python query_data.py export output.csv XAUUSD
```

## ☁️ 云服务器部署

详细部署步骤请参考 [deploy_guide.md](deploy_guide.md)

快速部署：
```bash
# 1. 上传项目到云服务器
scp -r gold_silver_crawler root@服务器IP:/root/

# 2. SSH登录服务器并安装
ssh root@服务器IP
cd gold_silver_crawler
bash start.sh

# 3. 设置为系统服务（可选）
sudo cp crawler.service /etc/systemd/system/
sudo systemctl enable crawler
sudo systemctl start crawler
```

## ⚙️ 配置说明

编辑 `config.py` 可修改以下配置：

```python
# 爬取间隔（秒）
CRAWL_INTERVAL = 60

# 数据保存目录
DATA_DIR = os.path.join(BASE_DIR, 'data')

# MongoDB配置（可选）
MONGODB_CONFIG = {
    'enabled': False,
    'host': 'localhost',
    'port': 27017,
}
```

## 📈 数据来源

- **新浪财经** - 免费公开API
- 数据仅供参考，投资有风险

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request

---

> ⚠️ **免责声明**：本项目仅供学习研究使用，数据来源于公开接口，不构成投资建议。
