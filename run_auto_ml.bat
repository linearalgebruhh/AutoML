@echo off
chcp 65001 >nul
echo 自动适应性机器学习脚本
echo ================================
echo.
echo 请选择要运行的数据集：
echo 1. Iris 鸢尾花分类数据集
echo 2. Poem 诗歌文本分类数据集
echo 3. 运行所有示例
echo 4. 自定义数据集路径
echo.
set /p choice="请输入选择 (1-4): "

if "%choice%"=="1" (
    echo.
    echo 运行 Iris 分类数据集...
    python auto_ml_script.py datasets/Iris.csv
) else if "%choice%"=="2" (
    echo.
    echo 运行 Poem 文本分类数据集...
    python auto_ml_script.py datasets/poem.csv
) else if "%choice%"=="3" (
    echo.
    echo 运行所有示例...
    python example_usage.py
) else if "%choice%"=="4" (
    set /p filepath="请输入数据集文件路径: "
    echo.
    echo 运行自定义数据集...
    python auto_ml_script.py "%filepath%"
) else (
    echo 无效选择，运行默认数据集...
    python auto_ml_script.py datasets/Iris.csv
)

echo.
echo 按任意键退出...
pause >nul
