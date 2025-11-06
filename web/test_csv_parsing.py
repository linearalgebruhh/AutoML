#!/usr/bin/env python3
"""
测试CSV解析功能
处理包含分号和引号的复杂CSV格式
"""

import pandas as pd
import csv
import io
from pathlib import Path

def test_csv_parsing():
    """测试CSV解析功能"""
    
    # 创建测试CSV内容
    test_csv_content = '''fixed acidity;"volatile acidity";"citric acid";"residual sugar";"chlorides";"free sulfur dioxide";"total sulfur dioxide";"density";"pH";"sulphates";"alcohol";"quality"
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5
7.8;0.88;0;2.6;0.098;25;67;0.9968;3.2;0.68;9.8;5
7.8;0.76;0.04;2.3;0.092;15;54;0.997;3.26;0.65;9.8;5
11.2;0.28;0.56;1.9;0.075;17;60;0.998;3.16;0.58;9.8;6
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5'''
    
    print("原始CSV内容:")
    print(test_csv_content)
    print("\n" + "="*50 + "\n")
    
    # 方法1: 标准pandas解析
    print("方法1: 标准pandas解析")
    try:
        df1 = pd.read_csv(io.StringIO(test_csv_content), sep=';')
        print("成功!")
        print("列名:", list(df1.columns))
        print("形状:", df1.shape)
        print("前3行:")
        print(df1.head(3))
    except Exception as e:
        print(f"失败: {e}")
    
    print("\n" + "-"*30 + "\n")
    
    # 方法2: 手动解析列名
    print("方法2: 手动解析列名")
    try:
        lines = test_csv_content.strip().split('\n')
        header_line = lines[0]
        
        # 手动解析列名
        columns = []
        current_col = ""
        in_quotes = False
        quote_char = None
        
        for char in header_line:
            if char in ['"', "'"] and not in_quotes:
                in_quotes = True
                quote_char = char
            elif char == quote_char and in_quotes:
                in_quotes = False
                quote_char = None
            elif char == ';' and not in_quotes:
                columns.append(current_col.strip().strip('"\''))
                current_col = ""
            else:
                current_col += char
        
        # 添加最后一个列名
        if current_col:
            columns.append(current_col.strip().strip('"\''))
        
        print("解析的列名:", columns)
        
        # 清理列名
        cleaned_columns = []
        for col in columns:
            col = col.strip().strip('"\'')
            col = col.replace(' ', '_').replace(';', '_').replace(',', '_')
            if not col:
                col = f"column_{len(cleaned_columns)}"
            cleaned_columns.append(col)
        
        print("清理后的列名:", cleaned_columns)
        
        # 使用清理后的列名读取数据
        df2 = pd.read_csv(io.StringIO(test_csv_content), sep=';', names=cleaned_columns, skiprows=1)
        print("成功!")
        print("形状:", df2.shape)
        print("前3行:")
        print(df2.head(3))
        
    except Exception as e:
        print(f"失败: {e}")
    
    print("\n" + "-"*30 + "\n")
    
    # 方法3: 使用csv模块
    print("方法3: 使用csv模块")
    try:
        rows = []
        for line in test_csv_content.strip().split('\n'):
            reader = csv.reader(io.StringIO(line), delimiter=';', quotechar='"')
            rows.append(next(reader))
        
        print("解析的行数:", len(rows))
        print("列数:", len(rows[0]) if rows else 0)
        
        if rows:
            headers = rows[0]
            cleaned_headers = []
            for header in headers:
                header = header.strip().strip('"\'')
                header = header.replace(' ', '_').replace(';', '_').replace(',', '_')
                if not header:
                    header = f"column_{len(cleaned_headers)}"
                cleaned_headers.append(header)
            
            print("清理后的列名:", cleaned_headers)
            
            # 创建DataFrame
            data = rows[1:] if len(rows) > 1 else []
            df3 = pd.DataFrame(data, columns=cleaned_headers)
            
            # 尝试转换数据类型
            for col in df3.columns:
                try:
                    df3[col] = pd.to_numeric(df3[col], errors='ignore')
                except:
                    pass
            
            print("成功!")
            print("形状:", df3.shape)
            print("数据类型:")
            print(df3.dtypes)
            print("前3行:")
            print(df3.head(3))
        
    except Exception as e:
        print(f"失败: {e}")

if __name__ == "__main__":
    test_csv_parsing()
