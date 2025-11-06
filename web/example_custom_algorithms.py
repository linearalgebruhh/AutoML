#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手写算法使用示例
展示如何使用集成的自定义机器学习算法进行训练和可视化
"""

import sys
import os
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification, make_regression, make_blobs
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.algorithms_custom import AlgorithmFactory
from app.training import _get_model, _calculate_metrics, _generate_visualization_data

def example_classification():
    """分类算法示例"""
    print("🔍 分类算法示例 - 手写逻辑回归")
    print("=" * 50)
    
    # 创建分类数据
    X, y = make_classification(n_samples=200, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 使用手写逻辑回归
    model = AlgorithmFactory.create_algorithm('logistic_regression', max_iter=1000, learning_rate=0.01)
    
    print(f"📊 训练数据形状: {X_train.shape}")
    print(f"📊 测试数据形状: {X_test.shape}")
    
    # 训练模型
    model.fit(X_train, y_train)
    print("✅ 模型训练完成")
    
    # 预测
    y_pred = model.predict(X_test)
    print(f"🔮 预测完成，预测样本数: {len(y_pred)}")
    
    # 计算指标
    metrics = _calculate_metrics(y_test, y_pred, 'classification', model)
    print(f"📈 准确率: {metrics['accuracy']:.3f}")
    print(f"📈 精确率: {metrics['precision']:.3f}")
    print(f"📈 召回率: {metrics['recall']:.3f}")
    print(f"📈 F1分数: {metrics['f1_score']:.3f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'classification')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    # 显示模型权重
    if 'model_weights' in viz_data:
        weights = viz_data['model_weights']['weights']
        bias = viz_data['model_weights']['bias']
        print(f"⚖️ 模型权重: {[f'{w:.3f}' for w in weights]}")
        print(f"⚖️ 偏置: {bias:.3f}")
    
    return model, viz_data

def example_regression():
    """回归算法示例"""
    print("\n🔍 回归算法示例 - 手写线性回归")
    print("=" * 50)
    
    # 创建回归数据
    X, y = make_regression(n_samples=200, n_features=4, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 使用手写线性回归
    model = AlgorithmFactory.create_algorithm('linear_regression')
    
    print(f"📊 训练数据形状: {X_train.shape}")
    print(f"📊 测试数据形状: {X_test.shape}")
    
    # 训练模型
    model.fit(X_train, y_train)
    print("✅ 模型训练完成")
    
    # 预测
    y_pred = model.predict(X_test)
    print(f"🔮 预测完成，预测样本数: {len(y_pred)}")
    
    # 计算指标
    metrics = _calculate_metrics(y_test, y_pred, 'regression', model)
    print(f"📈 R²分数: {metrics['r2_score']:.3f}")
    print(f"📈 均方误差: {metrics['mse']:.3f}")
    print(f"📈 平均绝对误差: {metrics['mae']:.3f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'regression')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    # 显示回归系数
    if 'coefficients' in viz_data:
        weights = viz_data['coefficients']['weights']
        bias = viz_data['coefficients']['bias']
        print(f"⚖️ 回归系数: {[f'{w:.3f}' for w in weights]}")
        print(f"⚖️ 截距: {bias:.3f}")
    
    return model, viz_data

def example_clustering():
    """聚类算法示例"""
    print("\n🔍 聚类算法示例 - 手写K-Means")
    print("=" * 50)
    
    # 创建聚类数据
    X, y = make_blobs(n_samples=200, centers=3, random_state=42)
    
    # 使用手写K-Means
    model = AlgorithmFactory.create_algorithm('kmeans', n_clusters=3)
    
    print(f"📊 数据形状: {X.shape}")
    
    # 训练模型
    model.fit(X)
    print("✅ 模型训练完成")
    
    # 预测聚类标签
    labels = model.predict(X)
    print(f"🔮 聚类完成，发现 {len(np.unique(labels))} 个聚类")
    
    # 计算指标
    metrics = _calculate_metrics(y, labels, 'clustering', model)
    print(f"📈 轮廓系数: {metrics['silhouette_score']:.3f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, labels, model, 'clustering')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    # 显示聚类中心
    if hasattr(model, 'centroids'):
        print(f"🎯 聚类中心数: {len(model.centroids)}")
        for i, center in enumerate(model.centroids):
            print(f"   中心 {i}: ({center[0]:.3f}, {center[1]:.3f})")
    
    return model, viz_data

def example_dimensionality_reduction():
    """降维算法示例"""
    print("\n🔍 降维算法示例 - 手写PCA")
    print("=" * 50)
    
    # 创建高维数据
    X, y = make_classification(n_samples=200, n_features=10, n_classes=2, random_state=42)
    
    # 使用手写PCA
    model = AlgorithmFactory.create_algorithm('pca', n_components=2)
    
    print(f"📊 原始数据形状: {X.shape}")
    
    # 训练模型
    model.fit(X)
    print("✅ 模型训练完成")
    
    # 降维变换
    X_transformed = model.transform(X)
    print(f"🔮 降维完成，新形状: {X_transformed.shape}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, y, model, 'dimensionality_reduction')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    # 显示解释方差比
    if hasattr(model, 'explained_variance_ratio'):
        print(f"📈 解释方差比: {[f'{ratio:.3f}' for ratio in model.explained_variance_ratio]}")
        cumulative = np.cumsum(model.explained_variance_ratio)
        print(f"📈 累积解释方差: {[f'{cum:.3f}' for cum in cumulative]}")
    
    return model, viz_data

def example_reinforcement_learning():
    """强化学习算法示例"""
    print("\n🔍 强化学习算法示例 - 手写Q-Learning")
    print("=" * 50)
    
    # 创建状态数据
    X, y = make_classification(n_samples=100, n_features=4, n_classes=2, random_state=42)
    
    # 使用手写Q-Learning
    model = AlgorithmFactory.create_algorithm('q_learning', learning_rate=0.1, epsilon=0.1)
    
    print(f"📊 状态数据形状: {X.shape}")
    
    # 训练模型
    model.fit(X)
    print("✅ 模型训练完成")
    
    # 预测动作
    actions = model.predict(X[:10])
    print(f"🔮 动作预测完成，预测了 {len(actions)} 个动作")
    
    # 计算指标
    metrics = _calculate_metrics(y[:10], actions, 'reinforcement_learning', model)
    print(f"📈 总奖励: {metrics['total_rewards']:.3f}")
    print(f"📈 平均奖励: {metrics['avg_reward']:.3f}")
    print(f"📈 最终奖励: {metrics['final_reward']:.3f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, actions, model, 'reinforcement_learning')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    # 显示Q表信息
    if hasattr(model, 'q_table'):
        print(f"🧠 Q表状态数: {len(model.q_table)}")
        if model.q_table:
            sample_state = list(model.q_table.keys())[0]
            sample_q_values = model.q_table[sample_state]
            print(f"🧠 示例状态 {sample_state} 的Q值: {[f'{q:.3f}' for q in sample_q_values]}")
    
    return model, viz_data

def main():
    """主函数 - 运行所有示例"""
    print("🚀 手写机器学习算法使用示例")
    print("=" * 60)
    
    try:
        # 分类示例
        classification_model, classification_viz = example_classification()
        
        # 回归示例
        regression_model, regression_viz = example_regression()
        
        # 聚类示例
        clustering_model, clustering_viz = example_clustering()
        
        # 降维示例
        pca_model, pca_viz = example_dimensionality_reduction()
        
        # 强化学习示例
        rl_model, rl_viz = example_reinforcement_learning()
        
        print("\n🎉 所有示例运行完成！")
        print("\n📋 总结:")
        print(f"  ✅ 分类算法: 逻辑回归 - 训练完成")
        print(f"  ✅ 回归算法: 线性回归 - 训练完成")
        print(f"  ✅ 聚类算法: K-Means - 训练完成")
        print(f"  ✅ 降维算法: PCA - 降维成功")
        print(f"  ✅ 强化学习: Q-Learning - 训练完成")
        
    except Exception as e:
        print(f"❌ 示例运行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
