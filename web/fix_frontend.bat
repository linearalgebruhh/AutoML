@echo off
chcp 65001 >nul
echo AutoML 前端问题修复工具
echo ================================
echo.

echo 1. 检查当前目录...
cd frontend
if not exist "package.json" (
    echo 错误: 未找到 package.json，请确保在正确的目录中运行
    pause
    exit /b 1
)

echo 2. 清理旧的依赖...
if exist "node_modules" (
    echo 删除 node_modules 目录...
    rmdir /s /q node_modules
)

if exist "package-lock.json" (
    echo 删除 package-lock.json...
    del package-lock.json
)

echo 3. 重新安装依赖...
npm install

if %errorlevel% neq 0 (
    echo 依赖安装失败，请检查网络连接和npm配置
    pause
    exit /b 1
)

echo 4. 检查Vue组件...
if not exist "src\views\HelloWorld.vue" (
    echo 警告: 未找到 HelloWorld.vue 组件
)

echo 5. 启动开发服务器...
echo 前端将在 http://localhost:5173 启动
echo 按 Ctrl+C 停止服务
echo.
npm run dev
