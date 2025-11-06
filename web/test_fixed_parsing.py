#!/usr/bin/env python3
"""
测试修复后的CSV解析功能
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from pathlib import Path
import tempfile
import pandas as pd

def _parse_csv_with_fallback_fixed(file_path: Path, encoding: str):
    """修复后的CSV解析函数"""
    
    methods = [
        # 方法1: 尝试分号分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=';', quotechar='"'),
        
        # 方法2: 尝试逗号分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=',', quotechar='"'),
        
        # 方法3: 自动检测分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=None, engine='python'),
    ]
    
    for i, method in enumerate(methods):
        try:
            df = method()
            if not df.empty and len(df.columns) > 1:  # 确保有多列
                print(f"CSV解析成功，使用方法 {i+1}")
                return df
            elif not df.empty and len(df.columns) == 1:
                # 如果只有一列，可能是分隔符错误，继续尝试下一个方法
                print(f"方法 {i+1} 只解析出1列，可能是分隔符错误，尝试下一个方法")
                continue
        except Exception as e:
            print(f"CSV解析方法 {i+1} 失败: {e}")
            continue
    
    raise ValueError("所有CSV解析方法都失败了")

def test_fixed_parsing():
    """测试修复后的解析功能"""
    
    # 创建测试CSV内容
    test_csv_content = '''fixed acidity;"volatile acidity";"citric acid";"residual sugar";"chlorides";"free sulfur dioxide";"total sulfur dioxide";"density";"pH";"sulphates";"alcohol";"quality"
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5
7.8;0.88;0;2.6;0.098;25;67;0.9968;3.2;0.68;9.8;5
7.8;0.76;0.04;2.3;0.092;15;54;0.997;3.26;0.65;9.8;5
11.2;0.28;0.56;1.9;0.075;17;60;0.998;3.16;0.58;9.8;6
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5'''
    
    print("测试修复后的CSV解析功能")
    print("="*50)
    print("原始CSV内容:")
    print(test_csv_content)
    print("\n" + "="*50 + "\n")
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        f.write(test_csv_content)
        temp_file_path = f.name
    
    try:
        # 测试解析
        file_path = Path(temp_file_path)
        df = _parse_csv_with_fallback_fixed(file_path, 'utf-8')
        
        print("✅ 解析成功!")
        print(f"列数: {len(df.columns)}")
        print(f"行数: {len(df)}")
        print("列名:", list(df.columns))
        print("前3行数据:")
        print(df.head(3))
        
        # 验证结果
        if len(df.columns) == 12:
            print("✅ 列数正确，解析正常")
        else:
            print(f"❌ 列数错误，期望12列，实际{len(df.columns)}列")
            
    except Exception as e:
        print(f"❌ 解析失败: {e}")
    finally:
        # 清理临时文件
        os.unlink(temp_file_path)

if __name__ == "__main__":
    test_fixed_parsing()
