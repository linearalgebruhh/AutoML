#!/usr/bin/env python3
"""
创建测试CSV文件并验证解析
"""

import pandas as pd
from pathlib import Path

def create_test_csv():
    """创建测试CSV文件"""
    
    # 创建测试数据
    data = {
        'fixed acidity': [7.4, 7.8, 7.8, 11.2, 7.4],
        'volatile acidity': [0.7, 0.88, 0.76, 0.28, 0.7],
        'citric acid': [0, 0, 0.04, 0.56, 0],
        'residual sugar': [1.9, 2.6, 2.3, 1.9, 1.9],
        'chlorides': [0.076, 0.098, 0.092, 0.075, 0.076],
        'free sulfur dioxide': [11, 25, 15, 17, 11],
        'total sulfur dioxide': [34, 67, 54, 60, 34],
        'density': [0.9978, 0.9968, 0.997, 0.998, 0.9978],
        'pH': [3.51, 3.2, 3.26, 3.16, 3.51],
        'sulphates': [0.56, 0.68, 0.65, 0.58, 0.56],
        'alcohol': [9.4, 9.8, 9.8, 9.8, 9.4],
        'quality': [5, 5, 5, 6, 5]
    }
    
    df = pd.DataFrame(data)
    
    # 保存为分号分隔的CSV
    test_file_path = Path('test_wine_data.csv')
    df.to_csv(test_file_path, sep=';', index=False)
    
    print("创建测试CSV文件:")
    print(f"文件路径: {test_file_path}")
    print(f"文件大小: {test_file_path.stat().st_size} bytes")
    
    # 读取并验证
    print("\n验证文件内容:")
    with open(test_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        print("前500个字符:")
        print(content[:500])
    
    # 使用pandas读取验证
    print("\n使用pandas读取验证:")
    df_read = pd.read_csv(test_file_path, sep=';')
    print(f"列数: {len(df_read.columns)}")
    print(f"行数: {len(df_read)}")
    print("列名:", list(df_read.columns))
    
    return test_file_path

def test_parsing_methods(file_path):
    """测试不同的解析方法"""
    
    print("\n测试不同解析方法:")
    print("="*50)
    
    # 方法1: 分号分隔符
    try:
        df1 = pd.read_csv(file_path, sep=';')
        print(f"方法1 (sep=';'): ✅ 成功 - {len(df1.columns)}列, {len(df1)}行")
    except Exception as e:
        print(f"方法1 (sep=';'): ❌ 失败 - {e}")
    
    # 方法2: 逗号分隔符
    try:
        df2 = pd.read_csv(file_path, sep=',')
        print(f"方法2 (sep=','): ✅ 成功 - {len(df2.columns)}列, {len(df2)}行")
        if len(df2.columns) == 1:
            print("  ⚠️  所有列被识别为一列")
    except Exception as e:
        print(f"方法2 (sep=','): ❌ 失败 - {e}")
    
    # 方法3: 自动检测
    try:
        df3 = pd.read_csv(file_path, sep=None, engine='python')
        print(f"方法3 (自动检测): ✅ 成功 - {len(df3.columns)}列, {len(df3)}行")
    except Exception as e:
        print(f"方法3 (自动检测): ❌ 失败 - {e}")

if __name__ == "__main__":
    # 创建测试文件
    test_file = create_test_csv()
    
    # 测试解析方法
    test_parsing_methods(test_file)
    
    # 清理
    test_file.unlink()
    print(f"\n清理测试文件: {test_file}")
