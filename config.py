"""
黄金白银行情爬虫配置文件
"""

import os

# ========== 爬虫配置 ==========
# 爬取间隔（秒）
CRAWL_INTERVAL = 60  # 每分钟爬取一次

# 重试次数
MAX_RETRY = 3

# 超时时间（秒）
TIMEOUT = 10

# ========== 数据源配置 ==========
# 新浪财经API（免费公开接口）
DATA_SOURCES = {
    # 黄金相关
    'XAUUSD': {  # 伦敦金/国际黄金
        'name': '国际黄金',
        'url': 'https://hq.sinajs.cn/list=hf_GC',
        'source': 'sina'
    },
    'AU9999': {  # 上海黄金交易所AU9999
        'name': '黄金AU9999',
        'url': 'https://hq.sinajs.cn/list=AU0',
        'source': 'sina'
    },
    'AU_TD': {  # 黄金T+D
        'name': '黄金T+D',
        'url': 'https://hq.sinajs.cn/list=AUD',
        'source': 'sina'
    },
    
    # 白银相关
    'XAGUSD': {  # 伦敦银/国际白银
        'name': '国际白银',
        'url': 'https://hq.sinajs.cn/list=hf_SI',
        'source': 'sina'
    },
    'AG9999': {  # 上海黄金交易所AG9999
        'name': '白银AG9999',
        'url': 'https://hq.sinajs.cn/list=AG0',
        'source': 'sina'
    },
    'AG_TD': {  # 白银T+D
        'name': '白银T+D',
        'url': 'https://hq.sinajs.cn/list=AGD',
        'source': 'sina'
    },
}

# ========== 数据存储配置 ==========
# 数据保存目录（云服务器上建议使用绝对路径）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# 确保数据目录存在
os.makedirs(DATA_DIR, exist_ok=True)

# SQLite数据库文件路径
SQLITE_DB_PATH = os.path.join(DATA_DIR, 'gold_silver_data.db')

# CSV文件保存路径
CSV_FILE_PATH = os.path.join(DATA_DIR, 'gold_silver_history.csv')

# ========== MongoDB配置（可选） ==========
# 如果需要使用MongoDB，请填写以下配置
MONGODB_CONFIG = {
    'enabled': False,  # 是否启用MongoDB
    'host': 'localhost',
    'port': 27017,
    'username': '',  # 如果有认证则填写
    'password': '',
    'database': 'gold_silver_db',
    'collection': 'price_data'
}

# ========== 日志配置 ==========
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, 'crawler.log')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR

# ========== 通知配置（可选） ==========
# 当价格异常波动时发送通知
ALERT_CONFIG = {
    'enabled': False,
    'price_change_threshold': 0.05,  # 5%的涨跌幅触发通知
    # 可以配置邮件、钉钉、企业微信等
}
