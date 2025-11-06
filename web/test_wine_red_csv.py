#!/usr/bin/env python3
"""
测试winequality-red.csv文件的解析
"""

import pandas as pd
from pathlib import Path

def test_wine_red_csv():
    """测试winequality-red.csv文件解析"""
    
    file_path = Path('../datasets/winequality-red.csv')
    
    print("测试winequality-red.csv文件解析")
    print("="*50)
    print(f"文件路径: {file_path}")
    print(f"文件存在: {file_path.exists()}")
    
    if not file_path.exists():
        print("❌ 文件不存在")
        return
    
    # 读取文件前几行查看格式
    print("\n文件前3行内容:")
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i < 3:
                print(f"第{i+1}行: {line.strip()}")
            else:
                break
    
    print("\n" + "="*50)
    
    # 测试不同的解析方法
    methods = [
        ("分号分隔符", lambda: pd.read_csv(file_path, sep=';')),
        ("逗号分隔符", lambda: pd.read_csv(file_path, sep=',')),
        ("自动检测", lambda: pd.read_csv(file_path, sep=None, engine='python')),
        ("分号+引号处理", lambda: pd.read_csv(file_path, sep=';', quotechar='"')),
    ]
    
    for name, method in methods:
        try:
            df = method()
            print(f"\n{name}:")
            print(f"  ✅ 成功 - 列数: {len(df.columns)}, 行数: {len(df)}")
            print(f"  列名: {list(df.columns)[:5]}...")  # 只显示前5个列名
            
            if len(df.columns) == 1:
                print(f"  ⚠️  所有列被识别为一列")
                print(f"  第一列内容: {df.iloc[0, 0][:100]}...")
            elif len(df.columns) > 1:
                print(f"  ✅ 正确解析为{len(df.columns)}列")
                
        except Exception as e:
            print(f"\n{name}:")
            print(f"  ❌ 失败: {e}")

if __name__ == "__main__":
    test_wine_red_csv()
