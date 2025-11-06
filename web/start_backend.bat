@echo off
chcp 65001 >nul
echo 启动 AutoML 后端服务...
echo ================================
cd backend
echo 正在安装依赖...
pip install -r requirements.txt
echo.
echo 启动后端服务 (端口 8000)...
python main.py
pause
