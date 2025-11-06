@echo off
chcp 65001 >nul
echo 启动 AutoML 前端服务...
echo ================================
cd frontend
echo 正在安装依赖...
npm install
echo.
echo 启动前端服务 (端口 5173)...
npm run dev
pause
