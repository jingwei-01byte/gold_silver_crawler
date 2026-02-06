#!/bin/bash
# Linux/Mac 云服务器启动脚本

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 创建必要的目录
mkdir -p data logs

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "安装/更新依赖..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# 启动爬虫
echo "启动黄金白银行情爬虫..."
echo "数据将保存在: $SCRIPT_DIR/data"
echo "日志将保存在: $SCRIPT_DIR/logs"
echo "使用 Ctrl+C 停止爬虫"
echo "========================================"

python crawler.py
