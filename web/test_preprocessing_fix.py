#!/usr/bin/env python3
"""
测试修复后的数据预处理功能
"""

import pandas as pd
from pathlib import Path
import tempfile
import shutil

def _preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """数据预处理 - 修复版本"""
    # 删除完全空的行和列
    df = df.dropna(how='all').dropna(axis=1, how='all')
    
    # 处理列名 - 更全面的清理
    def clean_column_name(col, index=0):
        if isinstance(col, str):
            # 去除前后空格和特殊字符
            col = col.strip()
            # 去除引号
            col = col.strip('"\'')
            # 替换特殊字符为下划线
            col = col.replace(';', '_').replace(',', '_').replace(' ', '_')
            # 去除多余的下划线
            col = '_'.join([part for part in col.split('_') if part])
            # 确保列名不为空
            if not col:
                col = f"column_{index}"
        return col
    
    # 清理列名
    df.columns = [clean_column_name(col, i) for i, col in enumerate(df.columns)]
    
    # 处理重复列名
    seen = {}
    new_columns = []
    for col in df.columns:
        if col in seen:
            seen[col] += 1
            new_columns.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            new_columns.append(col)
    df.columns = new_columns
    
    # 处理ID列（通常不需要用于训练）
    id_columns = [col for col in df.columns if col.lower() in ['id', 'index', '序号', 'unnamed_0']]
    if id_columns:
        df = df.drop(columns=id_columns)
    
    # 确保至少有一列数据
    if df.empty or len(df.columns) == 0:
        raise ValueError("预处理后数据为空")
    
    return df

def test_preprocessing():
    """测试数据预处理功能"""
    
    # 复制winequality-red.csv到临时位置
    source_file = Path('../datasets/winequality-red.csv')
    temp_file = Path('temp_wine_red.csv')
    
    if source_file.exists():
        shutil.copy2(source_file, temp_file)
        print("已复制winequality-red.csv到临时文件")
    else:
        print("❌ 源文件不存在")
        return
    
    try:
        # 读取CSV文件
        print("读取CSV文件...")
        df = pd.read_csv(temp_file, sep=';')
        print(f"原始数据: {df.shape[0]}行 x {df.shape[1]}列")
        print("原始列名:", list(df.columns))
        
        # 数据预处理
        print("\n开始数据预处理...")
        df_processed = _preprocess_dataframe(df)
        print(f"预处理后: {df_processed.shape[0]}行 x {df_processed.shape[1]}列")
        print("清理后列名:", list(df_processed.columns))
        
        # 检查是否有问题
        if len(df_processed.columns) == 1:
            print("❌ 问题：预处理后只有1列")
        else:
            print("✅ 预处理成功，列数正确")
            
        print("\n前3行数据:")
        print(df_processed.head(3))
        
    except Exception as e:
        print(f"❌ 预处理失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理临时文件
        if temp_file.exists():
            temp_file.unlink()
            print(f"\n清理临时文件: {temp_file}")

if __name__ == "__main__":
    test_preprocessing()
