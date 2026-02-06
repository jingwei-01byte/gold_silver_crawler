@echo off
chcp 65001 >nul
REM Windows 启动脚本

REM 获取脚本所在目录
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM 创建必要的目录
if not exist data mkdir data
if not exist logs mkdir logs

REM 检查虚拟环境
if not exist venv (
    echo 创建Python虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装/更新依赖...
pip install -q --upgrade pip
pip install -q -r requirements.txt

REM 启动爬虫
echo 启动黄金白银行情爬虫...
echo 数据将保存在: %SCRIPT_DIR%data
echo 日志将保存在: %SCRIPT_DIR%logs
echo 按 Ctrl+C 停止爬虫
echo ========================================

python crawler.py

pause
