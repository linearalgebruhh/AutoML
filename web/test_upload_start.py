#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上传功能测试启动脚本
"""

import subprocess
import sys
import time
import os
import webbrowser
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

def check_backend():
    """检查后端服务"""
    print("🔍 检查后端服务...")
    
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("  ✅ 后端服务运行正常")
            return True
        else:
            print(f"  ❌ 后端服务响应异常: {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print("  ❌ 后端服务未运行")
        return False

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

def test_upload_api():
    """测试上传API"""
    print("\n🧪 测试上传API...")
    
    try:
        import requests
        import tempfile
        import pandas as pd
        
        # 创建测试CSV文件
        df = pd.DataFrame({
            'feature1': [1, 2, 3, 4, 5],
            'feature2': [2, 4, 6, 8, 10],
            'target': [0, 1, 0, 1, 0]
        })
        
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        df.to_csv(temp_file.name, index=False)
        temp_file.close()
        
        # 测试上传
        with open(temp_file.name, 'rb') as f:
            files = {'file': f}
            response = requests.post('http://localhost:8000/datasets/upload', files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"  ✅ 上传API测试成功")
            print(f"   数据集ID: {result['dataset_id']}")
            print(f"   任务类型: {result['dataset_info']['task_type']}")
            print(f"   数据形状: {result['dataset_info']['shape']}")
            
            # 清理测试文件
            os.unlink(temp_file.name)
            return True
        else:
            print(f"  ❌ 上传API测试失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return False
            
    except Exception as e:
        print(f"  ❌ 上传API测试出错: {e}")
        return False

def open_test_page():
    """打开测试页面"""
    print("\n🌐 打开测试页面...")
    
    test_file = Path(__file__).parent / "test_upload_simple.html"
    
    if test_file.exists():
        file_url = f"file://{test_file.absolute()}"
        webbrowser.open(file_url)
        print(f"  ✅ 已打开测试页面: {file_url}")
        return True
    else:
        print(f"  ❌ 测试文件不存在: {test_file}")
        return False

def main():
    """主函数"""
    print("🎯 上传功能测试启动器")
    print("=" * 50)
    
    # 检查后端服务
    if not check_backend():
        print("\n📦 启动后端服务...")
        backend_process = start_backend()
        if not backend_process:
            print("\n❌ 后端启动失败，无法进行测试")
            return False
    else:
        backend_process = None
    
    # 测试上传API
    if not test_upload_api():
        print("\n❌ 上传API测试失败")
        return False
    
    # 打开测试页面
    open_test_page()
    
    print("\n" + "=" * 50)
    print("🎉 上传功能测试准备完成！")
    print("\n📋 测试信息:")
    print("  🔧 后端API: http://localhost:8000")
    print("  📤 上传接口: POST /datasets/upload")
    print("  🌐 测试页面: 已自动打开")
    print("\n🎯 测试步骤:")
    print("  1. 在测试页面中选择或拖拽CSV文件")
    print("  2. 查看上传结果和数据集信息")
    print("  3. 验证任务类型识别是否正确")
    print("\n💡 测试提示:")
    print("  • 可以上传任何CSV格式文件")
    print("  • 系统会自动识别任务类型")
    print("  • 支持多种编码格式")
    print("  • 文件大小限制10MB")
    
    try:
        # 等待用户中断
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 正在停止服务...")
        
        # 停止后端
        if backend_process:
            backend_process.terminate()
            print("  ✅ 后端服务已停止")
        
        print("👋 测试完成")

if __name__ == "__main__":
    main()
