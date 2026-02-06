# 黄金白银行情爬虫 - 云服务器部署指南

## 📋 项目说明

这是一个能在云服务器上长期运行的黄金白银行情爬虫，使用新浪财经免费API获取实时数据。

### 支持的数据品种
- **国际黄金** (XAUUSD) - 伦敦金
- **国际白银** (XAGUSD) - 伦敦银  
- **黄金AU9999** - 上海黄金交易所
- **白银AG9999** - 上海黄金交易所
- **黄金T+D** - 上海黄金交易所延期合约
- **白银T+D** - 上海黄金交易所延期合约

---

## 🚀 快速开始

### 方式一：直接运行（适合测试）

```bash
# 1. 进入项目目录
cd gold_silver_crawler

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行爬虫
python crawler.py
```

### 方式二：使用虚拟环境（推荐）

```bash
# 1. 进入项目目录
cd gold_silver_crawler

# 2. 创建虚拟环境
python3 -m venv venv

# 3. 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或: venv\Scripts\activate.bat  # Windows

# 4. 安装依赖
pip install -r requirements.txt

# 5. 运行爬虫
python crawler.py
```

---

## ☁️ 云服务器部署（详细步骤）

### 第一步：购买云服务器

推荐使用以下云服务商：
- **阿里云**：ECS 共享型 n4（1核2G）约 35元/月
- **腾讯云**：轻量应用服务器（1核2G）约 40元/月
- **华为云**：云耀云服务器（1核2G）约 36元/月

**系统选择**：Ubuntu 20.04/22.04 LTS 或 CentOS 7/8

### 第二步：连接到云服务器

```bash
# 使用 SSH 连接（Windows可用 PowerShell 或 Git Bash）
ssh root@你的服务器IP

# 输入密码（首次连接会提示保存指纹，输入 yes）
```

### 第三步：安装 Python 环境

```bash
# 更新系统
apt update && apt upgrade -y  # Ubuntu/Debian
# 或: yum update -y  # CentOS

# 安装 Python3 和 pip
apt install -y python3 python3-pip python3-venv git

# 验证安装
python3 --version
pip3 --version
```

### 第四步：上传项目到服务器

#### 方式 A：使用 Git（推荐）

```bash
# 1. 在服务器上安装 git
apt install -y git

# 2. 克隆项目（如果已上传到 GitHub）
git clone https://github.com/你的用户名/gold-silver-crawler.git
cd gold-silver-crawler
```

#### 方式 B：使用 SCP/SFTP

```bash
# 本地电脑执行，将项目上传到服务器
scp -r gold_silver_crawler root@你的服务器IP:/root/

# 然后 SSH 登录服务器
cd gold_silver_crawler
```

#### 方式 C：使用宝塔面板（图形化）

```bash
# 安装宝塔面板
wget -O install.sh http://download.bt.cn/install/install-ubuntu_6.0.sh
bash install.sh

# 访问面板地址，在文件管理器中上传项目
```

### 第五步：配置并启动爬虫

```bash
# 进入项目目录
cd ~/gold_silver_crawler

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 测试运行一次
python crawler.py --once

# 如果正常，启动定时任务模式
python crawler.py
```

按 `Ctrl+C` 可以停止爬虫。

---

## 🔧 设置为系统服务（推荐）

让爬虫在后台长期运行，并在服务器重启后自动启动。

### 1. 创建系统服务文件

```bash
# 复制服务文件到系统目录
sudo cp crawler.service /etc/systemd/system/

# 编辑服务文件（修改路径为你的实际路径）
sudo nano /etc/systemd/system/crawler.service
```

需要修改的内容：
```ini
User=ubuntu                    # 改为你的用户名
WorkingDirectory=/home/ubuntu/gold_silver_crawler    # 改为实际路径
ExecStart=/home/ubuntu/gold_silver_crawler/venv/bin/python /home/ubuntu/gold_silver_crawler/crawler.py
```

### 2. 启动服务

```bash
# 重新加载服务配置
sudo systemctl daemon-reload

# 启动爬虫服务
sudo systemctl start crawler

# 设置开机自启
sudo systemctl enable crawler

# 查看运行状态
sudo systemctl status crawler
```

### 3. 常用服务命令

```bash
# 启动/停止/重启
sudo systemctl start crawler
sudo systemctl stop crawler
sudo systemctl restart crawler

# 查看日志
sudo journalctl -u crawler -f

# 查看实时输出
tail -f /home/ubuntu/gold_silver_crawler/logs/crawler.log
```

---

## 📁 数据保存位置

### 文件结构

```
gold_silver_crawler/
├── crawler.py              # 主爬虫程序
├── config.py               # 配置文件
├── query_data.py           # 数据查询工具
├── requirements.txt        # Python依赖
├── start.sh                # 启动脚本
├── crawler.service         # 系统服务配置
├── data/                   # 数据目录 ⭐
│   ├── gold_silver_data.db     # SQLite数据库（主数据）
│   ├── gold_silver_history.csv # CSV历史数据
│   └── gold_silver_YYYYMMDD.csv # 每日备份
└── logs/                   # 日志目录 ⭐
    └── crawler.log         # 运行日志
```

### 数据存储说明

| 存储方式 | 文件位置 | 用途 | 优点 |
|---------|---------|------|------|
| **SQLite** | `data/gold_silver_data.db` | 主数据库，存储所有历史数据 | 轻量、无需安装、支持SQL查询 |
| **CSV** | `data/gold_silver_YYYYMMDD.csv` | 每日数据备份 | 方便用 Excel 查看 |
| **日志** | `logs/crawler.log` | 运行日志 | 查看爬虫运行状态 |

### 查看数据

#### 方法1：使用查询工具
```bash
# 查看数据摘要
python query_data.py

# 查看特定品种历史
python query_data.py history XAUUSD 7

# 导出数据
python query_data.py export output.csv XAUUSD
```

#### 方法2：直接查看CSV
```bash
# 下载到本地查看
cp data/gold_silver_data.db /var/www/html/  # 可以配合Nginx下载

# 或使用 scp 下载到本地
scp root@服务器IP:/root/gold_silver_crawler/data/gold_silver_20250206.csv ./
```

#### 方法3：使用 SQLite 命令行
```bash
# 进入 SQLite 交互模式
sqlite3 data/gold_silver_data.db

# 常用命令
.tables                    # 查看所有表
.schema price_data         # 查看表结构
SELECT * FROM price_data ORDER BY timestamp DESC LIMIT 10;
.quit                      # 退出
```

---

## 🔒 安全建议

### 1. 防火墙设置
```bash
# 只开放必要端口（如SSH的22端口）
ufw default deny incoming
ufw default allow outgoing
ufw allow 22
ufw enable
```

### 2. 定期备份数据
```bash
# 创建备份脚本
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d)
cp /root/gold_silver_crawler/data/gold_silver_data.db /backup/gold_silver_backup_$DATE.db
# 只保留最近30天备份
find /backup -name "gold_silver_backup_*.db" -mtime +30 -delete
EOF
chmod +x backup.sh

# 添加到定时任务
crontab -e
# 添加: 0 2 * * * /root/backup.sh  # 每天凌晨2点备份
```

### 3. 监控爬虫状态
```bash
# 检查进程是否在运行
ps aux | grep crawler

# 检查数据是否更新
stat data/gold_silver_data.db
```

---

## 🛠️ 配置修改

编辑 `config.py` 文件可以修改爬虫配置：

```python
# 修改爬取间隔（默认60秒）
CRAWL_INTERVAL = 60

# 修改数据保存路径
DATA_DIR = "/data/gold_silver"  # 可以改为挂载的数据盘

# 启用MongoDB（可选）
MONGODB_CONFIG = {
    'enabled': True,
    'host': 'localhost',
    'port': 27017,
    ...
}
```

修改配置后需要重启爬虫：
```bash
sudo systemctl restart crawler
```

---

## ❓ 常见问题

### Q1: 爬虫启动后没有数据？
- 检查网络连接：`ping hq.sinajs.cn`
- 检查日志：`tail -f logs/crawler.log`
- 可能是新浪API限制，稍后重试

### Q2: 如何修改爬取频率？
- 编辑 `config.py` 中的 `CRAWL_INTERVAL`（单位：秒）
- 不建议设置太频繁（<30秒），可能被限制

### Q3: 数据盘满了怎么办？
- 清理旧日志：`find logs -name "*.log" -mtime +7 -delete`
- 导出并清空数据库：
  ```bash
  python query_data.py export backup.csv
  sqlite3 data/gold_silver_data.db "DELETE FROM price_data; VACUUM;"
  ```

### Q4: 如何远程查看数据？
- 方案1：使用宝塔面板的文件管理器
- 方案2：安装 Web 版数据库管理工具
  ```bash
  pip install datasette
  datasette serve data/gold_silver_data.db -h 0.0.0.0 -p 8001
  # 然后访问 http://服务器IP:8001
  ```

---

## 📞 技术支持

如有问题，可以：
1. 查看日志文件 `logs/crawler.log`
2. 检查系统服务状态 `sudo systemctl status crawler`
3. 查看 README.md 了解更多详情
