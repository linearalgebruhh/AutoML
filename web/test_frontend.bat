@echo off
chcp 65001 >nul
echo 启动 AutoML 前端测试...
echo ================================
cd frontend
echo 检查依赖...
npm list vue
echo.
echo 启动开发服务器...
npm run dev
