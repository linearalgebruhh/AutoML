#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试手写算法集成到训练系统
验证算法能够正确训练并生成可视化数据
"""

import sys
import os
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification, make_regression, make_blobs
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.algorithms_custom import AlgorithmFactory
from app.training import _get_model, _calculate_metrics, _generate_visualization_data

def test_custom_algorithms():
    """测试手写算法集成"""
    print("🧪 测试手写算法集成到训练系统")
    print("=" * 60)
    
    # 测试分类算法
    print("\n📊 测试分类算法...")
    X_class, y_class = make_classification(n_samples=200, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X_class, y_class, test_size=0.2, random_state=42)
    
    classification_algorithms = [
        'logistic_regression', 'svm', 'knn', 'decision_tree', 
        'random_forest', 'naive_bayes', 'gradient_boosting'
    ]
    
    for alg_name in classification_algorithms:
        try:
            print(f"\n  🔍 测试 {alg_name}...")
            
            # 创建模型
            model = _get_model(alg_name, {}, 'classification', use_custom=True)
            print(f"    ✅ 模型创建成功: {type(model).__name__}")
            
            # 训练模型
            model.fit(X_train, y_train)
            print(f"    ✅ 模型训练完成")
            
            # 预测
            y_pred = model.predict(X_test)
            print(f"    ✅ 预测完成，预测样本数: {len(y_pred)}")
            
            # 计算指标
            metrics = _calculate_metrics(y_test, y_pred, 'classification', model)
            print(f"    📈 准确率: {metrics.get('accuracy', 0):.3f}")
            
            # 生成可视化数据
            viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'classification')
            print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
            
            # 检查是否有自定义可视化数据
            if hasattr(model, 'get_visualization_data'):
                custom_viz = model.get_visualization_data(X_test, y_test)
                if custom_viz:
                    print(f"    🎨 自定义可视化数据: {list(custom_viz.keys())}")
            
        except Exception as e:
            print(f"    ❌ {alg_name} 测试失败: {e}")
    
    # 测试回归算法
    print("\n📈 测试回归算法...")
    X_reg, y_reg = make_regression(n_samples=200, n_features=4, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X_reg, y_reg, test_size=0.2, random_state=42)
    
    try:
        print(f"\n  🔍 测试 linear_regression...")
        model = _get_model('linear_regression', {}, 'regression', use_custom=True)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        metrics = _calculate_metrics(y_test, y_pred, 'regression', model)
        print(f"    📈 R²分数: {metrics.get('r2_score', 0):.3f}")
        
        viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, 'regression')
        print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
        
    except Exception as e:
        print(f"    ❌ linear_regression 测试失败: {e}")
    
    # 测试聚类算法
    print("\n🎯 测试聚类算法...")
    X_cluster, y_cluster = make_blobs(n_samples=200, centers=3, random_state=42)
    
    try:
        print(f"\n  🔍 测试 kmeans...")
        model = _get_model('kmeans', {'n_clusters': 3}, 'clustering', use_custom=True)
        model.fit(X_cluster)
        y_pred = model.predict(X_cluster)
        
        metrics = _calculate_metrics(y_cluster, y_pred, 'clustering', model)
        print(f"    📈 轮廓系数: {metrics.get('silhouette_score', 0):.3f}")
        
        viz_data = _generate_visualization_data(X_cluster, X_cluster, y_cluster, y_cluster, y_pred, model, 'clustering')
        print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
        
        # 检查聚类中心
        if hasattr(model, 'centroids'):
            print(f"    🎯 聚类中心数: {len(model.centroids)}")
        
    except Exception as e:
        print(f"    ❌ kmeans 测试失败: {e}")
    
    # 测试降维算法
    print("\n📉 测试降维算法...")
    try:
        print(f"\n  🔍 测试 pca...")
        model = _get_model('pca', {'n_components': 2}, 'dimensionality_reduction', use_custom=True)
        model.fit(X_class)
        X_transformed = model.transform(X_class)
        
        print(f"    📊 降维结果形状: {X_transformed.shape}")
        
        viz_data = _generate_visualization_data(X_class, X_class, y_class, y_class, y_class, model, 'dimensionality_reduction')
        print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
        
        # 检查解释方差比
        if hasattr(model, 'explained_variance_ratio'):
            print(f"    📈 解释方差比: {model.explained_variance_ratio}")
        
    except Exception as e:
        print(f"    ❌ pca 测试失败: {e}")
    
    # 测试强化学习算法
    print("\n🤖 测试强化学习算法...")
    try:
        print(f"\n  🔍 测试 q_learning...")
        model = _get_model('q_learning', {}, 'reinforcement_learning', use_custom=True)
        model.fit(X_class)
        y_pred = model.predict(X_class[:10])
        
        metrics = _calculate_metrics(y_class[:10], y_pred, 'reinforcement_learning', model)
        print(f"    📈 总奖励: {metrics.get('total_rewards', 0):.3f}")
        
        viz_data = _generate_visualization_data(X_class, X_class, y_class, y_class, y_pred, model, 'reinforcement_learning')
        print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
        
        # 检查Q表
        if hasattr(model, 'q_table'):
            print(f"    🧠 Q表状态数: {len(model.q_table)}")
        
    except Exception as e:
        print(f"    ❌ q_learning 测试失败: {e}")
    
    print("\n✅ 手写算法集成测试完成！")

def test_algorithm_factory():
    """测试算法工厂"""
    print("\n🏭 测试算法工厂...")
    
    try:
        # 获取算法信息
        alg_info = AlgorithmFactory.get_algorithm_info()
        print(f"    📋 算法类别数: {len(alg_info)}")
        
        for category, subcategories in alg_info.items():
            print(f"    📂 {category}:")
            for subcategory, algorithms in subcategories.items():
                print(f"      📁 {subcategory}: {len(algorithms)} 个算法")
                for alg in algorithms[:3]:  # 显示前3个算法
                    print(f"        🔧 {alg['name']} ({alg['id']})")
        
        # 测试创建算法
        test_algorithms = [
            ('logistic_regression', {}),
            ('linear_regression', {}),
            ('kmeans', {'n_clusters': 3}),
            ('pca', {'n_components': 2}),
            ('q_learning', {})
        ]
        
        for alg_name, params in test_algorithms:
            try:
                model = AlgorithmFactory.create_algorithm(alg_name, **params)
                print(f"    ✅ {alg_name} 创建成功: {type(model).__name__}")
            except Exception as e:
                print(f"    ❌ {alg_name} 创建失败: {e}")
        
    except Exception as e:
        print(f"    ❌ 算法工厂测试失败: {e}")

def test_visualization_data():
    """测试可视化数据生成"""
    print("\n🎨 测试可视化数据生成...")
    
    # 创建测试数据
    X, y = make_classification(n_samples=100, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # 测试不同算法的可视化
    test_cases = [
        ('logistic_regression', 'classification'),
        ('linear_regression', 'regression'),
        ('kmeans', 'clustering'),
        ('pca', 'dimensionality_reduction')
    ]
    
    for alg_name, task_type in test_cases:
        try:
            print(f"\n  🔍 测试 {alg_name} 可视化...")
            
            if task_type == 'regression':
                X_reg, y_reg = make_regression(n_samples=100, n_features=2, random_state=42)
                X_train, X_test, y_train, y_test = train_test_split(X_reg, y_reg, test_size=0.3, random_state=42)
            elif task_type == 'clustering':
                X_cluster, y_cluster = make_blobs(n_samples=100, centers=3, random_state=42)
                X_train = X_test = X_cluster
                y_train = y_test = y_cluster
            elif task_type == 'dimensionality_reduction':
                X_train = X_test = X
                y_train = y_test = y
            
            # 创建和训练模型
            model = _get_model(alg_name, {}, task_type, use_custom=True)
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            
            # 生成可视化数据
            viz_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, task_type)
            
            print(f"    📊 可视化数据类型: {list(viz_data.keys())}")
            
            # 检查散点图数据
            if 'scatter' in viz_data:
                points = viz_data['scatter'].get('points', [])
                print(f"    📈 散点图数据点: {len(points)}")
                
                if 'centroids' in viz_data['scatter']:
                    centroids = viz_data['scatter']['centroids']
                    print(f"    🎯 聚类中心: {len(centroids)}")
            
            # 检查其他可视化数据
            for viz_type, data in viz_data.items():
                if viz_type != 'scatter':
                    print(f"    📊 {viz_type}: {type(data).__name__}")
            
        except Exception as e:
            print(f"    ❌ {alg_name} 可视化测试失败: {e}")

if __name__ == "__main__":
    print("🚀 开始测试手写算法集成...")
    
    # 测试算法工厂
    test_algorithm_factory()
    
    # 测试算法集成
    test_custom_algorithms()
    
    # 测试可视化数据生成
    test_visualization_data()
    
    print("\n🎉 所有测试完成！")
