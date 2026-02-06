"""
数据查询工具
用于查询和分析爬取的黄金白银数据
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import config
import os


class DataQuery:
    """数据查询类"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.SQLITE_DB_PATH
    
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def get_latest_prices(self) -> List[Dict]:
        """获取所有品种最新价格"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取每个品种的最新一条数据
        cursor.execute('''
            SELECT p1.* FROM price_data p1
            INNER JOIN (
                SELECT symbol, MAX(timestamp) as max_time
                FROM price_data
                GROUP BY symbol
            ) p2 ON p1.symbol = p2.symbol AND p1.timestamp = p2.max_time
            ORDER BY p1.symbol
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_price_history(self, symbol: str, days: int = 7) -> pd.DataFrame:
        """获取指定品种的历史数据"""
        conn = self.get_connection()
        
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        query = '''
            SELECT * FROM price_data 
            WHERE symbol = ? AND timestamp >= ?
            ORDER BY timestamp ASC
        '''
        
        df = pd.read_sql_query(query, conn, params=(symbol, start_date))
        conn.close()
        
        return df
    
    def get_price_stats(self, symbol: str, days: int = 7) -> Dict:
        """获取价格统计信息"""
        df = self.get_price_history(symbol, days)
        
        if df.empty:
            return {}
        
        return {
            'symbol': symbol,
            'days': days,
            'latest_price': df['price'].iloc[-1],
            'avg_price': df['price'].mean(),
            'max_price': df['price'].max(),
            'min_price': df['price'].min(),
            'price_range': df['price'].max() - df['price'].min(),
            'total_records': len(df),
            'avg_change_pct': df['change_pct'].mean(),
            'volatility': df['price'].std()
        }
    
    def get_all_symbols(self) -> List[str]:
        """获取所有品种代码"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT DISTINCT symbol FROM price_data ORDER BY symbol')
        rows = cursor.fetchall()
        conn.close()
        
        return [row[0] for row in rows]
    
    def export_data(self, filepath: str, symbol: str = None, 
                    start_date: str = None, end_date: str = None):
        """导出数据到CSV"""
        conn = self.get_connection()
        
        query = 'SELECT * FROM price_data WHERE 1=1'
        params = []
        
        if symbol:
            query += ' AND symbol = ?'
            params.append(symbol)
        if start_date:
            query += ' AND timestamp >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND timestamp <= ?'
            params.append(end_date)
        
        query += ' ORDER BY timestamp ASC'
        
        df = pd.read_sql_query(query, conn, params=params)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        conn.close()
        
        print(f"数据已导出到: {filepath}")
        print(f"共导出 {len(df)} 条记录")
    
    def print_summary(self):
        """打印数据摘要"""
        print("\n" + "=" * 80)
        print("黄金白银行情数据摘要")
        print("=" * 80)
        
        # 最新价格
        latest = self.get_latest_prices()
        if latest:
            print("\n【最新价格】")
            print(f"{'品种':<12} {'名称':<12} {'价格':<12} {'涨跌幅':<10} {'更新时间':<20}")
            print("-" * 80)
            for item in latest:
                change_str = f"{item['change_pct']:+.2f}%"
                print(f"{item['symbol']:<12} {item['name']:<12} {item['price']:<12.2f} {change_str:<10} {item['timestamp']:<20}")
        
        # 数据统计
        symbols = self.get_all_symbols()
        print(f"\n【数据统计】")
        print(f"共有品种: {len(symbols)}")
        print(f"品种列表: {', '.join(symbols)}")
        
        # 每个品种的记录数
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT symbol, name, COUNT(*) as count, 
                   MIN(timestamp) as first_time, MAX(timestamp) as last_time
            FROM price_data 
            GROUP BY symbol
        ''')
        stats = cursor.fetchall()
        conn.close()
        
        print("\n【各品种数据量】")
        print(f"{'品种':<12} {'名称':<12} {'记录数':<10} {'最早时间':<20} {'最晚时间':<20}")
        print("-" * 80)
        for row in stats:
            print(f"{row[0]:<12} {row[1] or 'N/A':<12} {row[2]:<10} {row[3]:<20} {row[4]:<20}")
        
        print("\n" + "=" * 80)


def main():
    """主函数"""
    import sys
    
    query = DataQuery()
    
    if len(sys.argv) < 2:
        # 默认显示摘要
        query.print_summary()
        return
    
    command = sys.argv[1]
    
    if command == 'summary':
        query.print_summary()
    
    elif command == 'history':
        symbol = sys.argv[2] if len(sys.argv) > 2 else 'XAUUSD'
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 7
        df = query.get_price_history(symbol, days)
        print(f"\n{symbol} 最近{days}天数据:")
        print(df.to_string())
    
    elif command == 'stats':
        symbol = sys.argv[2] if len(sys.argv) > 2 else 'XAUUSD'
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 7
        stats = query.get_price_stats(symbol, days)
        print(f"\n{symbol} 统计信息:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
    
    elif command == 'export':
        filepath = sys.argv[2] if len(sys.argv) > 2 else 'export_data.csv'
        symbol = sys.argv[3] if len(sys.argv) > 3 else None
        query.export_data(filepath, symbol)
    
    else:
        print("未知命令")
        print("用法: python query_data.py [summary|history|stats|export]")


if __name__ == '__main__':
    main()
