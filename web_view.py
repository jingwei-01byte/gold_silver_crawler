"""
简单的Web界面 - 用于远程查看行情数据
需要安装: pip install flask
"""

from flask import Flask, jsonify, render_template_string
import sqlite3
import json
from datetime import datetime
import config

app = Flask(__name__)

# HTML模板
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>黄金白银行情监控</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { 
            text-align: center; 
            color: white; 
            margin-bottom: 30px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .update-time {
            text-align: center;
            color: rgba(255,255,255,0.8);
            margin-bottom: 20px;
        }
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }
        .card {
            background: white;
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }
        .card:hover { transform: translateY(-5px); }
        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }
        .symbol { 
            font-size: 14px; 
            color: #666; 
            font-weight: 600;
        }
        .name { 
            font-size: 20px; 
            font-weight: bold; 
            color: #333;
        }
        .price {
            font-size: 36px;
            font-weight: bold;
            color: #333;
            margin: 16px 0;
        }
        .change {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 16px;
            font-weight: 600;
        }
        .change.up {
            background: #e8f5e9;
            color: #2e7d32;
        }
        .change.down {
            background: #ffebee;
            color: #c62828;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 12px;
            margin-top: 16px;
            padding-top: 16px;
            border-top: 1px solid #eee;
        }
        .stat-item {
            text-align: center;
        }
        .stat-label {
            font-size: 12px;
            color: #999;
            margin-bottom: 4px;
        }
        .stat-value {
            font-size: 14px;
            color: #333;
            font-weight: 600;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            color: rgba(255,255,255,0.6);
            font-size: 14px;
        }
        .refresh-btn {
            display: block;
            width: 200px;
            margin: 20px auto;
            padding: 12px 24px;
            background: white;
            color: #667eea;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        .refresh-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 20px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🌟 黄金白银行情监控</h1>
        <p class="update-time">更新时间: {{ update_time }}</p>
        
        <button class="refresh-btn" onclick="location.reload()">🔄 刷新数据</button>
        
        <div class="cards">
            {% for item in data %}
            <div class="card">
                <div class="card-header">
                    <div>
                        <div class="symbol">{{ item.symbol }}</div>
                        <div class="name">{{ item.name }}</div>
                    </div>
                    <span class="change {% if item.change_pct >= 0 %}up{% else %}down{% endif %}">
                        {% if item.change_pct >= 0 %}📈 +{% else %}📉 {% endif %}{{ "%.2f"|format(item.change_pct) }}%
                    </span>
                </div>
                
                <div class="price">{{ "%.2f"|format(item.price) }}</div>
                
                <div class="stats">
                    <div class="stat-item">
                        <div class="stat-label">最高</div>
                        <div class="stat-value">{{ "%.2f"|format(item.high_price) }}</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">最低</div>
                        <div class="stat-value">{{ "%.2f"|format(item.low_price) }}</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">昨收</div>
                        <div class="stat-value">{{ "%.2f"|format(item.prev_close) }}</div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        
        <div class="footer">
            <p>数据来源: 新浪财经 | 数据仅供参考，投资有风险</p>
        </div>
    </div>
    
    <script>
        // 自动刷新 (30秒)
        setTimeout(function() {
            location.reload();
        }, 30000);
    </script>
</body>
</html>
'''


def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_latest_data():
    """获取最新数据"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p1.* FROM price_data p1
        INNER JOIN (
            SELECT symbol, MAX(timestamp) as max_time
            FROM price_data
            GROUP BY symbol
        ) p2 ON p1.symbol = p2.symbol AND p1.timestamp = p2.max_time
        ORDER BY 
            CASE p1.symbol
                WHEN 'XAUUSD' THEN 1
                WHEN 'AU9999' THEN 2
                WHEN 'AU_TD' THEN 3
                WHEN 'XAGUSD' THEN 4
                WHEN 'AG9999' THEN 5
                WHEN 'AG_TD' THEN 6
                ELSE 7
            END
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


@app.route('/')
def index():
    """主页"""
    data = get_latest_data()
    update_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    return render_template_string(HTML_TEMPLATE, data=data, update_time=update_time)


@app.route('/api/data')
def api_data():
    """API接口 - 返回JSON数据"""
    data = get_latest_data()
    return jsonify({
        'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'data': data
    })


@app.route('/api/history/<symbol>')
def api_history(symbol):
    """获取历史数据"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取最近100条数据
    cursor.execute('''
        SELECT * FROM price_data 
        WHERE symbol = ? 
        ORDER BY timestamp DESC 
        LIMIT 100
    ''', (symbol,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return jsonify({
        'symbol': symbol,
        'count': len(rows),
        'data': [dict(row) for row in rows]
    })


if __name__ == '__main__':
    print("启动Web服务...")
    print("访问地址: http://localhost:5000")
    print("API地址: http://localhost:5000/api/data")
    print("\n按 Ctrl+C 停止服务")
    
    # 允许外部访问，生产环境请设置 debug=False
    app.run(host='0.0.0.0', port=5000, debug=True)
