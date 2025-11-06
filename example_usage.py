#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动机器学习脚本使用示例
演示如何使用AutoML类进行机器学习任务
"""

from auto_ml_script import AutoML
import os

def example_iris_classification():
    """鸢尾花分类示例"""
    print("=== 鸢尾花分类示例 ===")
    
    auto_ml = AutoML()
    auto_ml.run('datasets/Iris.csv')

def example_poem_text_classification():
    """诗歌文本分类示例"""
    print("\n=== 诗歌文本分类示例 ===")
    
    auto_ml = AutoML()
    auto_ml.run('datasets/poem.csv')

def example_custom_dataset():
    """自定义数据集示例"""
    print("\n=== 自定义数据集示例 ===")
    
    # 创建示例回归数据集
    import pandas as pd
    import numpy as np
    
    # 生成示例数据
    np.random.seed(42)
    n_samples = 200
    
    # 特征
    X1 = np.random.normal(0, 1, n_samples)
    X2 = np.random.normal(0, 1, n_samples)
    X3 = np.random.normal(0, 1, n_samples)
    
    # 目标变量 (线性关系 + 噪声)
    y = 2 * X1 + 3 * X2 - X3 + np.random.normal(0, 0.1, n_samples)
    
    # 创建DataFrame
    data = pd.DataFrame({
        'Feature1': X1,
        'Feature2': X2,
        'Feature3': X3,
        'Target': y
    })
    
    # 保存临时文件
    temp_file = 'temp_regression_data.csv'
    data.to_csv(temp_file, index=False)
    
    try:
        auto_ml = AutoML()
        auto_ml.run(temp_file)
    finally:
        # 清理临时文件
        if os.path.exists(temp_file):
            os.remove(temp_file)

def example_clustering():
    """聚类示例"""
    print("\n=== 聚类示例 ===")
    
    # 创建示例聚类数据集
    import pandas as pd
    import numpy as np
    from sklearn.datasets import make_blobs
    
    # 生成聚类数据
    X, _ = make_blobs(n_samples=300, centers=4, n_features=2, 
                     random_state=42, cluster_std=1.5)
    
    # 创建DataFrame
    data = pd.DataFrame(X, columns=['Feature1', 'Feature2'])
    
    # 保存临时文件
    temp_file = 'temp_clustering_data.csv'
    data.to_csv(temp_file, index=False)
    
    try:
        auto_ml = AutoML()
        auto_ml.run(temp_file)
    finally:
        # 清理临时文件
        if os.path.exists(temp_file):
            os.remove(temp_file)

def main():
    """主函数 - 运行所有示例"""
    print("自动机器学习脚本使用示例")
    print("=" * 50)
    
    # 检查数据集是否存在
    if os.path.exists('datasets/Iris.csv'):
        example_iris_classification()
    else:
        print("Iris.csv 数据集不存在，跳过分类示例")
    
    if os.path.exists('datasets/poem.csv'):
        example_poem_text_classification()
    else:
        print("poem.csv 数据集不存在，跳过文本分类示例")
    
    # 运行自定义示例
    example_custom_dataset()
    example_clustering()
    
    print("\n所有示例运行完成！")

if __name__ == "__main__":
    main()
