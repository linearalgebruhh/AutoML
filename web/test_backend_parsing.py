#!/usr/bin/env python3
"""
测试后端CSV解析功能
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from pathlib import Path
import tempfile

# 模拟后端解析函数
def _parse_csv_with_fallback(file_path: Path, encoding: str):
    """使用多种方法解析CSV文件"""
    import pandas as pd
    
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
            if not df.empty:
                print(f"CSV解析成功，使用方法 {i+1}")
                return df
        except Exception as e:
            print(f"CSV解析方法 {i+1} 失败: {e}")
            continue
    
    raise ValueError("所有CSV解析方法都失败了")

def test_backend_parsing():
    """测试后端解析功能"""
    
    # 创建测试CSV内容
    test_csv_content = '''fixed acidity;"volatile acidity";"citric acid";"residual sugar";"chlorides";"free sulfur dioxide";"total sulfur dioxide";"density";"pH";"sulphates";"alcohol";"quality"
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5
7.8;0.88;0;2.6;0.098;25;67;0.9968;3.2;0.68;9.8;5
7.8;0.76;0.04;2.3;0.092;15;54;0.997;3.26;0.65;9.8;5
11.2;0.28;0.56;1.9;0.075;17;60;0.998;3.16;0.58;9.8;6
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5'''
    
    print("测试后端CSV解析功能")
    print("="*50)
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        f.write(test_csv_content)
        temp_file_path = f.name
    
    try:
        # 测试解析
        file_path = Path(temp_file_path)
        df = _parse_csv_with_fallback(file_path, 'utf-8')
        
        print("✅ 解析成功!")
        print(f"列数: {len(df.columns)}")
        print(f"行数: {len(df)}")
        print("列名:", list(df.columns))
        print("前3行数据:")
        print(df.head(3))
        
        # 检查是否有问题
        if len(df.columns) == 1:
            print("❌ 问题：所有列被识别为一列")
            print("第一列内容:", df.iloc[0, 0])
        else:
            print("✅ 列数正确，解析正常")
            
    except Exception as e:
        print(f"❌ 解析失败: {e}")
    finally:
        # 清理临时文件
        os.unlink(temp_file_path)

if __name__ == "__main__":
    test_backend_parsing()
