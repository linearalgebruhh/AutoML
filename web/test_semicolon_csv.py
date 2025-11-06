#!/usr/bin/env python3
"""
测试分号分隔符CSV解析
"""

import pandas as pd
import io

def test_semicolon_csv():
    """测试分号分隔符CSV解析"""
    
    # 创建测试CSV内容
    test_csv_content = '''fixed acidity;"volatile acidity";"citric acid";"residual sugar";"chlorides";"free sulfur dioxide";"total sulfur dioxide";"density";"pH";"sulphates";"alcohol";"quality"
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5
7.8;0.88;0;2.6;0.098;25;67;0.9968;3.2;0.68;9.8;5
7.8;0.76;0.04;2.3;0.092;15;54;0.997;3.26;0.65;9.8;5
11.2;0.28;0.56;1.9;0.075;17;60;0.998;3.16;0.58;9.8;6
7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5'''
    
    print("测试分号分隔符CSV解析")
    print("="*50)
    print("原始CSV内容:")
    print(test_csv_content)
    print("\n" + "="*50 + "\n")
    
    # 方法1: 使用分号分隔符
    print("方法1: 使用分号分隔符 (sep=';')")
    try:
        df1 = pd.read_csv(io.StringIO(test_csv_content), sep=';')
        print("✅ 成功!")
        print(f"列数: {len(df1.columns)}")
        print(f"行数: {len(df1)}")
        print("列名:", list(df1.columns))
        print("前3行数据:")
        print(df1.head(3))
        print()
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()
    
    # 方法2: 使用逗号分隔符
    print("方法2: 使用逗号分隔符 (sep=',')")
    try:
        df2 = pd.read_csv(io.StringIO(test_csv_content), sep=',')
        print("✅ 成功!")
        print(f"列数: {len(df2.columns)}")
        print(f"行数: {len(df2)}")
        print("列名:", list(df2.columns))
        print("前3行数据:")
        print(df2.head(3))
        print()
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()
    
    # 方法3: 自动检测分隔符
    print("方法3: 自动检测分隔符 (sep=None)")
    try:
        df3 = pd.read_csv(io.StringIO(test_csv_content), sep=None, engine='python')
        print("✅ 成功!")
        print(f"列数: {len(df3.columns)}")
        print(f"行数: {len(df3)}")
        print("列名:", list(df3.columns))
        print("前3行数据:")
        print(df3.head(3))
        print()
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()
    
    # 方法4: 手动解析
    print("方法4: 手动解析列名")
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
        print(f"列数: {len(columns)}")
        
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
        df4 = pd.read_csv(io.StringIO(test_csv_content), sep=';', names=cleaned_columns, skiprows=1)
        print("✅ 成功!")
        print(f"列数: {len(df4.columns)}")
        print(f"行数: {len(df4)}")
        print("前3行数据:")
        print(df4.head(3))
        print()
        
    except Exception as e:
        print(f"❌ 失败: {e}")
        print()

if __name__ == "__main__":
    test_semicolon_csv()
