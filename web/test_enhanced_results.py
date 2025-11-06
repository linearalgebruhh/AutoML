#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试增强的结果显示功能
验证新的指标计算和可视化数据生成
"""

import sys
import os
import numpy as np
from sklearn.datasets import make_classification, make_regression, make_blobs
from sklearn.model_selection import train_test_split

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.algorithms_custom import AlgorithmFactory
from app.training import _get_model, _calculate_metrics, _generate_visualization_data

def test_classification_results():
    """测试分类任务的结果显示"""
    print("🔍 测试分类任务结果显示")
    print("=" * 50)
    
    # 创建分类数据
    X, y = make_classification(n_samples=200, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 使用逻辑回归
    model = AlgorithmFactory.create_algorithm('logistic_regression', max_iter=1000, learning_rate=0.01)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    # 计算指标
    metrics = _calculate_metrics(y_test, y_pred, 'classification', model)
    print(f"📊 分类指标:")
    for metric_name, value in metrics.items():
        if metric_name != 'confusion_matrix':
            print(f"  {metric_name}: {value:.4f}")
        else:
            print(f"  {metric_name}: {value}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'classification')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    return metrics, viz_data

def test_regression_results():
    """测试回归任务的结果显示"""
    print("\n🔍 测试回归任务结果显示")
    print("=" * 50)
    
    # 创建回归数据
    X, y = make_regression(n_samples=200, n_features=4, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 使用线性回归
    model = AlgorithmFactory.create_algorithm('linear_regression')
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    # 计算指标
    metrics = _calculate_metrics(y_test, y_pred, 'regression', model)
    print(f"📊 回归指标:")
    for metric_name, value in metrics.items():
        print(f"  {metric_name}: {value:.4f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'regression')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    return metrics, viz_data

def test_clustering_results():
    """测试聚类任务的结果显示"""
    print("\n🔍 测试聚类任务结果显示")
    print("=" * 50)
    
    # 创建聚类数据
    X, y = make_blobs(n_samples=200, centers=3, random_state=42)
    
    # 使用K-Means
    model = AlgorithmFactory.create_algorithm('kmeans', n_clusters=3)
    model.fit(X)
    labels = model.predict(X)
    
    # 计算指标
    metrics = _calculate_metrics(y, labels, 'clustering', model)
    print(f"📊 聚类指标:")
    for metric_name, value in metrics.items():
        print(f"  {metric_name}: {value:.4f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, labels, model, 'clustering')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    return metrics, viz_data

def test_dimensionality_reduction_results():
    """测试降维任务的结果显示"""
    print("\n🔍 测试降维任务结果显示")
    print("=" * 50)
    
    # 创建高维数据
    X, y = make_classification(n_samples=200, n_features=10, n_classes=2, random_state=42)
    
    # 使用PCA
    model = AlgorithmFactory.create_algorithm('pca', n_components=2)
    model.fit(X)
    X_transformed = model.transform(X)
    
    # 计算指标（降维任务通常没有传统指标）
    metrics = {'n_components': model.n_components, 'explained_variance_ratio': model.explained_variance_ratio.tolist()}
    print(f"📊 降维指标:")
    for metric_name, value in metrics.items():
        print(f"  {metric_name}: {value}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, y, model, 'dimensionality_reduction')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    return metrics, viz_data

def test_reinforcement_learning_results():
    """测试强化学习任务的结果显示"""
    print("\n🔍 测试强化学习任务结果显示")
    print("=" * 50)
    
    # 创建状态数据
    X, y = make_classification(n_samples=100, n_features=4, n_classes=2, random_state=42)
    
    # 使用Q-Learning
    model = AlgorithmFactory.create_algorithm('q_learning', learning_rate=0.1, epsilon=0.1)
    model.fit(X)
    actions = model.predict(X[:10])
    
    # 计算指标
    metrics = _calculate_metrics(y[:10], actions, 'reinforcement_learning', model)
    print(f"📊 强化学习指标:")
    for metric_name, value in metrics.items():
        print(f"  {metric_name}: {value:.4f}")
    
    # 生成可视化数据
    viz_data = _generate_visualization_data(X, X, y, y, actions, model, 'reinforcement_learning')
    print(f"🎨 可视化数据类型: {list(viz_data.keys())}")
    
    return metrics, viz_data

def test_model_info_extraction():
    """测试模型信息提取"""
    print("\n🔍 测试模型信息提取")
    print("=" * 50)
    
    # 测试不同算法的信息提取
    algorithms = [
        ('logistic_regression', {'max_iter': 1000, 'learning_rate': 0.01}),
        ('linear_regression', {}),
        ('kmeans', {'n_clusters': 3, 'max_iter': 300}),
        ('pca', {'n_components': 2}),
        ('q_learning', {'learning_rate': 0.1, 'epsilon': 0.1})
    ]
    
    for alg_name, params in algorithms:
        try:
            model = AlgorithmFactory.create_algorithm(alg_name, **params)
            
            # 提取模型信息
            model_info = {
                'algorithm_name': alg_name,
                'model_type': type(model).__name__,
                'parameters': params,
                'is_custom': True
            }
            
            # 添加算法特定信息
            if hasattr(model, 'weights'):
                model_info['has_weights'] = True
                model_info['n_features'] = len(model.weights) if hasattr(model.weights, '__len__') else 1
            
            if hasattr(model, 'n_estimators'):
                model_info['n_estimators'] = model.n_estimators
            
            if hasattr(model, 'n_clusters'):
                model_info['n_clusters'] = model.n_clusters
            
            if hasattr(model, 'n_components'):
                model_info['n_components'] = model.n_components
            
            print(f"  ✅ {alg_name}: {model_info}")
            
        except Exception as e:
            print(f"  ❌ {alg_name} 信息提取失败: {e}")

def test_visualization_data_structure():
    """测试可视化数据结构"""
    print("\n🔍 测试可视化数据结构")
    print("=" * 50)
    
    # 测试分类可视化
    X, y = make_classification(n_samples=100, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    model = AlgorithmFactory.create_algorithm('logistic_regression')
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'classification')
    
    print("📊 分类可视化数据结构:")
    for viz_type, data in viz_data.items():
        print(f"  {viz_type}:")
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, list) and len(value) > 0:
                    print(f"    {key}: {len(value)} 个元素")
                else:
                    print(f"    {key}: {type(value).__name__}")
        else:
            print(f"    数据类型: {type(data).__name__}")

def main():
    """主函数"""
    print("🚀 增强结果显示功能测试")
    print("=" * 60)
    
    try:
        # 测试分类结果
        classification_metrics, classification_viz = test_classification_results()
        
        # 测试回归结果
        regression_metrics, regression_viz = test_regression_results()
        
        # 测试聚类结果
        clustering_metrics, clustering_viz = test_clustering_results()
        
        # 测试降维结果
        dr_metrics, dr_viz = test_dimensionality_reduction_results()
        
        # 测试强化学习结果
        rl_metrics, rl_viz = test_reinforcement_learning_results()
        
        # 测试模型信息提取
        test_model_info_extraction()
        
        # 测试可视化数据结构
        test_visualization_data_structure()
        
        print("\n🎉 所有测试完成！")
        print("\n📋 总结:")
        print(f"  ✅ 分类任务: {len(classification_metrics)} 个指标, {len(classification_viz)} 种可视化")
        print(f"  ✅ 回归任务: {len(regression_metrics)} 个指标, {len(regression_viz)} 种可视化")
        print(f"  ✅ 聚类任务: {len(clustering_metrics)} 个指标, {len(clustering_viz)} 种可视化")
        print(f"  ✅ 降维任务: {len(dr_metrics)} 个指标, {len(dr_viz)} 种可视化")
        print(f"  ✅ 强化学习: {len(rl_metrics)} 个指标, {len(rl_viz)} 种可视化")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
