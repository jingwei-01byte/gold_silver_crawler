"""
黄金白银行情爬虫主程序
支持新浪财经API获取实时行情数据
"""

import requests
import json
import re
import time
import logging
import sqlite3
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict

import config

# 配置日志
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class PriceData:
    """价格数据类"""
    symbol: str           # 代码
    name: str             # 名称
    price: float          # 当前价格
    open_price: float     # 开盘价
    high_price: float     # 最高价
    low_price: float      # 最低价
    prev_close: float     # 昨收价
    change: float         # 涨跌额
    change_pct: float     # 涨跌幅(%)
    volume: int           # 成交量
    timestamp: str        # 时间戳
    source: str           # 数据源
    
    def to_dict(self) -> Dict:
        return asdict(self)


class DatabaseManager:
    """数据库管理器 - 支持SQLite和MongoDB"""
    
    def __init__(self):
        self.sqlite_path = config.SQLITE_DB_PATH
        self.init_sqlite()
        
        # MongoDB支持（可选）
        self.mongo_client = None
        self.mongo_collection = None
        if config.MONGODB_CONFIG['enabled']:
            self.init_mongodb()
    
    def init_sqlite(self):
        """初始化SQLite数据库"""
        try:
            conn = sqlite3.connect(self.sqlite_path)
            cursor = conn.cursor()
            
            # 创建价格数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS price_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    open_price REAL,
                    high_price REAL,
                    low_price REAL,
                    prev_close REAL,
                    change REAL,
                    change_pct REAL,
                    volume INTEGER,
                    timestamp TEXT NOT NULL,
                    source TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建索引以提高查询性能
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_symbol_timestamp 
                ON price_data(symbol, timestamp)
            ''')
            
            conn.commit()
            conn.close()
            logger.info(f"SQLite数据库初始化完成: {self.sqlite_path}")
        except Exception as e:
            logger.error(f"SQLite数据库初始化失败: {e}")
            raise
    
    def init_mongodb(self):
        """初始化MongoDB连接"""
        try:
            from pymongo import MongoClient
            
            cfg = config.MONGODB_CONFIG
            if cfg['username'] and cfg['password']:
                uri = f"mongodb://{cfg['username']}:{cfg['password']}@{cfg['host']}:{cfg['port']}"
            else:
                uri = f"mongodb://{cfg['host']}:{cfg['port']}"
            
            self.mongo_client = MongoClient(uri)
            db = self.mongo_client[cfg['database']]
            self.mongo_collection = db[cfg['collection']]
            logger.info(f"MongoDB连接成功: {cfg['host']}:{cfg['port']}")
        except Exception as e:
            logger.error(f"MongoDB连接失败: {e}")
    
    def save_data(self, data: PriceData):
        """保存数据到数据库"""
        # 保存到SQLite
        self._save_to_sqlite(data)
        
        # 保存到MongoDB（如果启用）
        if self.mongo_collection:
            self._save_to_mongodb(data)
    
    def _save_to_sqlite(self, data: PriceData):
        """保存到SQLite"""
        try:
            conn = sqlite3.connect(self.sqlite_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO price_data 
                (symbol, name, price, open_price, high_price, low_price, 
                 prev_close, change, change_pct, volume, timestamp, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.symbol, data.name, data.price, data.open_price,
                data.high_price, data.low_price, data.prev_close,
                data.change, data.change_pct, data.volume,
                data.timestamp, data.source
            ))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"保存到SQLite失败: {e}")
    
    def _save_to_mongodb(self, data: PriceData):
        """保存到MongoDB"""
        try:
            self.mongo_collection.insert_one(data.to_dict())
        except Exception as e:
            logger.error(f"保存到MongoDB失败: {e}")
    
    def get_latest_data(self, symbol: str, limit: int = 100) -> List[Dict]:
        """获取最新数据"""
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM price_data 
            WHERE symbol = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (symbol, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def export_to_csv(self, filepath: str, symbol: Optional[str] = None):
        """导出数据到CSV文件"""
        conn = sqlite3.connect(self.sqlite_path)
        
        if symbol:
            query = f"SELECT * FROM price_data WHERE symbol = '{symbol}' ORDER BY timestamp"
        else:
            query = "SELECT * FROM price_data ORDER BY timestamp"
        
        import pandas as pd
        df = pd.read_sql_query(query, conn)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        conn.close()
        logger.info(f"数据已导出到: {filepath}")


class SinaFinanceCrawler:
    """新浪财经爬虫"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://finance.sina.com.cn'
        }
        self.session = requests.Session()
    
    def parse_sina_data(self, symbol: str, response_text: str) -> Optional[PriceData]:
        """解析新浪财经返回的数据"""
        try:
            # 新浪返回格式: var hq_str_hf_GC="价格,涨幅,买价,卖价,最高,最低,时间,...";
            # 或 var hq_str_AU0="名称,价格,涨幅,昨收,开盘,最高,最低,...";
            
            match = re.search(r'var hq_str_\w+="([^"]*)"', response_text)
            if not match:
                return None
            
            data_str = match.group(1)
            fields = data_str.split(',')
            
            if len(fields) < 5:
                return None
            
            # 获取配置信息
            symbol_config = config.DATA_SOURCES.get(symbol, {})
            name = symbol_config.get('name', symbol)
            
            # 根据不同品种格式解析
            if symbol in ['XAUUSD', 'XAGUSD']:  # 国际金银
                # 国际金银格式: 价格,涨幅,买价,卖价,最高,最低,时间,...
                price = float(fields[0]) if fields[0] else 0
                change_pct = float(fields[1]) if fields[1] else 0
                high_price = float(fields[4]) if len(fields) > 4 and fields[4] else price
                low_price = float(fields[5]) if len(fields) > 5 and fields[5] else price
                time_str = fields[6] if len(fields) > 6 else datetime.now().strftime('%H:%M:%S')
                
                # 计算涨跌额
                change = price * change_pct / 100
                prev_close = price - change
                open_price = prev_close  # 简化处理
                volume = 0
                
            else:  # 国内金银
                # 国内格式: 名称,价格,涨幅,昨收,开盘,最高,最低,成交量,...
                name = fields[0] if fields[0] else name
                price = float(fields[1]) if len(fields) > 1 and fields[1] else 0
                change_pct = float(fields[2]) if len(fields) > 2 and fields[2] else 0
                prev_close = float(fields[3]) if len(fields) > 3 and fields[3] else 0
                open_price = float(fields[4]) if len(fields) > 4 and fields[4] else 0
                high_price = float(fields[5]) if len(fields) > 5 and fields[5] else 0
                low_price = float(fields[6]) if len(fields) > 6 and fields[6] else 0
                # 成交量可能是小数格式，如 '8132.00'
                try:
                    volume = int(float(fields[7])) if len(fields) > 7 and fields[7] else 0
                except ValueError:
                    volume = 0
                
                change = price - prev_close
                time_str = datetime.now().strftime('%H:%M:%S')
            
            timestamp = datetime.now().strftime('%Y-%m-%d ') + time_str
            
            return PriceData(
                symbol=symbol,
                name=name,
                price=price,
                open_price=open_price,
                high_price=high_price,
                low_price=low_price,
                prev_close=prev_close,
                change=change,
                change_pct=change_pct,
                volume=volume,
                timestamp=timestamp,
                source='sina'
            )
            
        except Exception as e:
            logger.error(f"解析数据失败 {symbol}: {e}")
            return None
    
    def fetch_price(self, symbol: str, url: str) -> Optional[PriceData]:
        """获取单个品种价格"""
        for retry in range(config.MAX_RETRY):
            try:
                response = self.session.get(
                    url, 
                    headers=self.headers, 
                    timeout=config.TIMEOUT
                )
                response.encoding = 'gbk'
                
                if response.status_code == 200:
                    data = self.parse_sina_data(symbol, response.text)
                    if data:
                        logger.info(f"获取成功 {symbol}: {data.name} = {data.price}")
                        return data
                    else:
                        logger.warning(f"解析数据为空 {symbol}")
                else:
                    logger.warning(f"请求失败 {symbol}: HTTP {response.status_code}")
                    
            except Exception as e:
                logger.error(f"获取失败 {symbol} (重试{retry+1}): {e}")
                if retry < config.MAX_RETRY - 1:
                    time.sleep(1)
                    continue
        
        return None


class GoldSilverCrawler:
    """黄金白银行情爬虫主类"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.sina_crawler = SinaFinanceCrawler()
        self.running = False
        
        # 统计数据
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'start_time': None
        }
    
    def fetch_all_prices(self) -> List[PriceData]:
        """获取所有配置品种的价格"""
        results = []
        
        for symbol, cfg in config.DATA_SOURCES.items():
            self.stats['total_requests'] += 1
            
            data = self.sina_crawler.fetch_price(symbol, cfg['url'])
            
            if data:
                results.append(data)
                self.stats['successful_requests'] += 1
                # 保存到数据库
                self.db.save_data(data)
            else:
                self.stats['failed_requests'] += 1
            
            # 稍微延迟，避免请求过快
            time.sleep(0.5)
        
        return results
    
    def run_once(self):
        """运行一次爬取任务"""
        logger.info("=" * 50)
        logger.info("开始爬取黄金白银行情数据...")
        
        start_time = time.time()
        results = self.fetch_all_prices()
        elapsed = time.time() - start_time
        
        if results:
            logger.info(f"\n爬取完成! 耗时: {elapsed:.2f}秒")
            logger.info(f"成功获取 {len(results)}/{len(config.DATA_SOURCES)} 个品种数据")
            logger.info("\n当前行情:")
            logger.info("-" * 70)
            logger.info(f"{'品种':<15} {'名称':<12} {'价格':<12} {'涨跌幅':<10} {'时间':<20}")
            logger.info("-" * 70)
            for data in results:
                change_str = f"{data.change_pct:+.2f}%"
                logger.info(f"{data.symbol:<15} {data.name:<12} {data.price:<12.2f} {change_str:<10} {data.timestamp}")
            logger.info("-" * 70)
        else:
            logger.error("本次爬取未获取到任何数据")
        
        return results
    
    def run_scheduler(self):
        """启动定时任务"""
        import schedule
        
        self.running = True
        self.stats['start_time'] = datetime.now()
        
        logger.info("=" * 50)
        logger.info("启动黄金白银行情定时爬虫")
        logger.info(f"爬取间隔: {config.CRAWL_INTERVAL}秒")
        logger.info(f"数据保存: {config.DATA_DIR}")
        logger.info(f"开始时间: {self.stats['start_time']}")
        logger.info("=" * 50)
        
        # 立即执行一次
        self.run_once()
        
        # 设置定时任务
        schedule.every(config.CRAWL_INTERVAL).seconds.do(self.run_once)
        
        # 每小时导出CSV备份
        schedule.every().hour.do(self.export_daily_csv)
        
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n用户中断，爬虫停止")
            self.stop()
    
    def export_daily_csv(self):
        """导出每日数据到CSV"""
        today = datetime.now().strftime('%Y%m%d')
        filepath = os.path.join(config.DATA_DIR, f'gold_silver_{today}.csv')
        self.db.export_to_csv(filepath)
    
    def stop(self):
        """停止爬虫"""
        self.running = False
        
        # 打印统计信息
        logger.info("\n" + "=" * 50)
        logger.info("爬虫运行统计")
        logger.info("=" * 50)
        logger.info(f"运行时间: {self.stats['start_time']} ~ {datetime.now()}")
        logger.info(f"总请求数: {self.stats['total_requests']}")
        logger.info(f"成功请求: {self.stats['successful_requests']}")
        logger.info(f"失败请求: {self.stats['failed_requests']}")
        if self.stats['total_requests'] > 0:
            success_rate = self.stats['successful_requests'] / self.stats['total_requests'] * 100
            logger.info(f"成功率: {success_rate:.2f}%")
        logger.info("=" * 50)


def main():
    """主函数"""
    crawler = GoldSilverCrawler()
    
    # 检查命令行参数
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--once':
        # 只运行一次
        crawler.run_once()
    else:
        # 启动定时任务
        crawler.run_scheduler()


if __name__ == '__main__':
    import os
    main()
