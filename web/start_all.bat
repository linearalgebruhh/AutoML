@echo off
chcp 65001 >nul
echo AutoML Web 平台启动器
echo ================================
echo.
echo 正在启动后端和前端服务...
echo.

start "AutoML Backend" cmd /k "cd backend && pip install -r requirements.txt && python main.py"

timeout /t 3 >nul

start "AutoML Frontend" cmd /k "cd frontend && npm install && npm run dev"

echo.
echo 服务启动中...
echo 后端地址: http://localhost:8000
echo 前端地址: http://localhost:5173
echo.
echo 按任意键关闭所有服务...
pause

taskkill /f /im python.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
