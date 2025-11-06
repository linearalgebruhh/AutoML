#!/usr/bin/env python3
"""
模拟后端CSV解析过程
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from pathlib import Path
import tempfile
import shutil

def test_backend_csv_parsing():
    """模拟后端CSV解析过程"""
    
    # 复制winequality-red.csv到临时位置
    source_file = Path('../datasets/winequality-red.csv')
    temp_file = Path('temp_wine_red.csv')
    
    if source_file.exists():
        shutil.copy2(source_file, temp_file)
        print("已复制winequality-red.csv到临时文件")
    else:
        print("❌ 源文件不存在")
        return
    
    # 模拟后端解析函数
    def _parse_csv_with_fallback(file_path: Path, encoding: str):
        """模拟后端解析函数"""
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
                print(f"方法 {i+1} 结果: 列数={len(df.columns)}, 行数={len(df)}")
                
                if not df.empty and len(df.columns) > 1:  # 确保有多列
                    print(f"✅ CSV解析成功，使用方法 {i+1}")
                    return df
                elif not df.empty and len(df.columns) == 1:
                    # 如果只有一列，可能是分隔符错误，继续尝试下一个方法
                    print(f"⚠️  方法 {i+1} 只解析出1列，可能是分隔符错误，尝试下一个方法")
                    continue
            except Exception as e:
                print(f"❌ CSV解析方法 {i+1} 失败: {e}")
                continue
        
        raise ValueError("所有CSV解析方法都失败了")
    
    # 测试解析
    try:
        print("开始解析CSV文件...")
        df = _parse_csv_with_fallback(temp_file, 'utf-8')
        
        print("\n解析结果:")
        print(f"列数: {len(df.columns)}")
        print(f"行数: {len(df)}")
        print("列名:", list(df.columns))
        print("前3行数据:")
        print(df.head(3))
        
    except Exception as e:
        print(f"❌ 解析失败: {e}")
    finally:
        # 清理临时文件
        if temp_file.exists():
            temp_file.unlink()
            print(f"\n清理临时文件: {temp_file}")

if __name__ == "__main__":
    test_backend_csv_parsing()
