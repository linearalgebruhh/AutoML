#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手写算法快速启动脚本
"""

import subprocess
import sys
import time
import os
from pathlib import Path

def run_command(command, cwd=None):
    """运行命令"""
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"   错误: {e.stderr}")
        return False

def check_dependencies():
    """检查依赖"""
    print("🔍 检查依赖...")
    
    # 检查Python包
    required_packages = [
        'fastapi', 'uvicorn', 'pandas', 'numpy', 'scikit-learn'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} 未安装")
            return False
    
    return True

def start_backend():
    """启动后端服务"""
    print("\n🚀 启动后端服务...")
    
    backend_dir = Path(__file__).parent / "backend"
    
    if not backend_dir.exists():
        print(f"❌ 后端目录不存在: {backend_dir}")
        return False
    
    # 检查main.py是否存在
    main_file = backend_dir / "main.py"
    if not main_file.exists():
        print(f"❌ 主文件不存在: {main_file}")
        return False
    
    # 启动后端
    print("  启动FastAPI服务...")
    try:
        process = subprocess.Popen([
            sys.executable, "main.py"
        ], cwd=backend_dir)
        
        # 等待服务启动
        time.sleep(3)
        
        # 检查服务是否启动成功
        import requests
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("  ✅ 后端服务启动成功")
                return process
            else:
                print(f"  ❌ 后端服务启动失败: {response.status_code}")
                return None
        except requests.exceptions.RequestException:
            print("  ❌ 无法连接到后端服务")
            return None
            
    except Exception as e:
        print(f"  ❌ 启动后端服务失败: {e}")
        return None

def start_frontend():
    """启动前端服务"""
    print("\n🎨 启动前端服务...")
    
    frontend_dir = Path(__file__).parent / "frontend"
    
    if not frontend_dir.exists():
        print(f"❌ 前端目录不存在: {frontend_dir}")
        return False
    
    # 检查package.json是否存在
    package_file = frontend_dir / "package.json"
    if not package_file.exists():
        print(f"❌ package.json不存在: {package_file}")
        return False
    
    # 检查node_modules是否存在
    node_modules = frontend_dir / "node_modules"
    if not node_modules.exists():
        print("  📦 安装前端依赖...")
        if not run_command("npm install", cwd=frontend_dir):
            return False
    
    # 启动前端开发服务器
    print("  启动Vue.js开发服务器...")
    try:
        process = subprocess.Popen([
            "npm", "run", "dev"
        ], cwd=frontend_dir)
        
        # 等待服务启动
        time.sleep(5)
        
        print("  ✅ 前端服务启动成功")
        print("  🌐 前端地址: http://localhost:5173")
        return process
        
    except Exception as e:
        print(f"  ❌ 启动前端服务失败: {e}")
        return False

def test_algorithms():
    """测试算法"""
    print("\n🧪 测试手写算法...")
    
    test_file = Path(__file__).parent / "test_custom_algorithms.py"
    
    if not test_file.exists():
        print(f"❌ 测试文件不存在: {test_file}")
        return False
    
    # 运行测试
    if run_command(f"{sys.executable} {test_file}"):
        print("  ✅ 算法测试通过")
        return True
    else:
        print("  ❌ 算法测试失败")
        return False

def main():
    """主函数"""
    print("🎯 手写机器学习算法平台启动器")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        print("\n❌ 依赖检查失败，请安装所需包")
        print("   运行: pip install -r requirements.txt")
        return False
    
    # 启动后端
    backend_process = start_backend()
    if not backend_process:
        print("\n❌ 后端启动失败")
        return False
    
    # 启动前端
    frontend_process = start_frontend()
    if not frontend_process:
        print("\n❌ 前端启动失败")
        backend_process.terminate()
        return False
    
    # 测试算法
    if not test_algorithms():
        print("\n⚠️  算法测试失败，但服务已启动")
    
    print("\n" + "=" * 50)
    print("🎉 平台启动成功！")
    print("\n📋 服务信息:")
    print("  🔧 后端API: http://localhost:8000")
    print("  🎨 前端界面: http://localhost:5173")
    print("  📚 API文档: http://localhost:8000/docs")
    print("\n🎯 可用功能:")
    print("  ✅ 手写机器学习算法训练")
    print("  ✅ 实时训练状态监控")
    print("  ✅ 丰富的可视化展示")
    print("  ✅ 超参数动态配置")
    print("\n💡 使用提示:")
    print("  1. 打开浏览器访问 http://localhost:5173")
    print("  2. 选择数据集和算法")
    print("  3. 配置超参数")
    print("  4. 开始训练并查看结果")
    print("\n按 Ctrl+C 停止服务")
    
    try:
        # 等待用户中断
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 正在停止服务...")
        
        # 停止前端
        if frontend_process:
            frontend_process.terminate()
            print("  ✅ 前端服务已停止")
        
        # 停止后端
        if backend_process:
            backend_process.terminate()
            print("  ✅ 后端服务已停止")
        
        print("👋 服务已完全停止")

if __name__ == "__main__":
    main()
