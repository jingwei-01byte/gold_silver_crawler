"""
测试脚本 - 用于验证API可用性和数据格式
"""

import requests
import re
from datetime import datetime

def test_sina_api():
    """测试新浪API接口"""
    
    symbols = {
        'XAUUSD': 'https://hq.sinajs.cn/list=hf_GC',
        'XAGUSD': 'https://hq.sinajs.cn/list=hf_SI',
        'AU9999': 'https://hq.sinajs.cn/list=AU0',
        'AG9999': 'https://hq.sinajs.cn/list=AG0',
        'AU_TD': 'https://hq.sinajs.cn/list=AUD',
        'AG_TD': 'https://hq.sinajs.cn/list=AGD',
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://finance.sina.com.cn'
    }
    
    print("=" * 80)
    print("新浪黄金白银行情API测试")
    print("=" * 80)
    
    for symbol, url in symbols.items():
        print(f"\n【{symbol}】")
        print(f"URL: {url}")
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'gbk'
            
            print(f"状态码: {response.status_code}")
            print(f"返回数据: {response.text[:200]}...")
            
            # 解析数据
            match = re.search(r'var hq_str_\w+="([^"]*)"', response.text)
            if match:
                data_str = match.group(1)
                fields = data_str.split(',')
                print(f"字段数: {len(fields)}")
                print(f"字段内容: {fields[:10]}")  # 只显示前10个字段
            else:
                print("⚠️ 未解析到数据")
                
        except Exception as e:
            print(f"❌ 请求失败: {e}")
        
        print("-" * 80)


if __name__ == '__main__':
    test_sina_api()
