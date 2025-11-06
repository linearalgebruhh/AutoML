#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试算法参数调整功能
验证所有算法的参数都能正确设置和验证
"""

import sys
import os
import numpy as np
from sklearn.datasets import make_classification, make_regression, make_blobs

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.algorithms_custom import AlgorithmFactory

def test_parameter_validation():
    """测试参数验证功能"""
    print("🔧 测试参数验证功能")
    print("=" * 50)
    
    # 测试逻辑回归参数
    print("\n📊 测试逻辑回归参数...")
    try:
        # 正常参数
        model1 = AlgorithmFactory.create_algorithm(
            'logistic_regression',
            max_iter=500,
            learning_rate=0.05
        )
        print(f"  ✅ 正常参数: max_iter={model1.max_iter}, learning_rate={model1.learning_rate}")
        
        # 超出范围的参数
        model2 = AlgorithmFactory.create_algorithm(
            'logistic_regression',
            max_iter=50000,  # 超出最大值
            learning_rate=0.5  # 超出最大值
        )
        print(f"  ✅ 超出范围参数自动调整: max_iter={model2.max_iter}, learning_rate={model2.learning_rate}")
        
        # 类型转换
        model3 = AlgorithmFactory.create_algorithm(
            'logistic_regression',
            max_iter="1000",  # 字符串转整数
            learning_rate="0.01"  # 字符串转浮点数
        )
        print(f"  ✅ 类型转换: max_iter={model3.max_iter}, learning_rate={model3.learning_rate}")
        
    except Exception as e:
        print(f"  ❌ 逻辑回归参数测试失败: {e}")
    
    # 测试SVM参数
    print("\n📊 测试SVM参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'svm',
            C=10.0,
            kernel='rbf'
        )
        print(f"  ✅ SVM参数: C={model.C}, kernel={model.kernel}")
        
        # 测试无效核函数
        model2 = AlgorithmFactory.create_algorithm(
            'svm',
            C=5.0,
            kernel='invalid_kernel'  # 无效核函数
        )
        print(f"  ✅ 无效核函数处理: kernel={model2.kernel}")
        
    except Exception as e:
        print(f"  ❌ SVM参数测试失败: {e}")
    
    # 测试KNN参数
    print("\n📊 测试KNN参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'knn',
            n_neighbors=10
        )
        print(f"  ✅ KNN参数: n_neighbors={model.n_neighbors}")
        
    except Exception as e:
        print(f"  ❌ KNN参数测试失败: {e}")
    
    # 测试决策树参数
    print("\n📊 测试决策树参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'decision_tree',
            max_depth=5,
            min_samples_split=5
        )
        print(f"  ✅ 决策树参数: max_depth={model.max_depth}, min_samples_split={model.min_samples_split}")
        
    except Exception as e:
        print(f"  ❌ 决策树参数测试失败: {e}")
    
    # 测试随机森林参数
    print("\n📊 测试随机森林参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'random_forest',
            n_estimators=50,
            max_depth=8
        )
        print(f"  ✅ 随机森林参数: n_estimators={model.n_estimators}, max_depth={model.max_depth}")
        
    except Exception as e:
        print(f"  ❌ 随机森林参数测试失败: {e}")
    
    # 测试梯度提升参数
    print("\n📊 测试梯度提升参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'gradient_boosting',
            n_estimators=200,
            learning_rate=0.05
        )
        print(f"  ✅ 梯度提升参数: n_estimators={model.n_estimators}, learning_rate={model.learning_rate}")
        
    except Exception as e:
        print(f"  ❌ 梯度提升参数测试失败: {e}")
    
    # 测试K-Means参数
    print("\n📊 测试K-Means参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'kmeans',
            n_clusters=5,
            max_iter=500
        )
        print(f"  ✅ K-Means参数: n_clusters={model.n_clusters}, max_iter={model.max_iter}")
        
    except Exception as e:
        print(f"  ❌ K-Means参数测试失败: {e}")
    
    # 测试PCA参数
    print("\n📊 测试PCA参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'pca',
            n_components=3
        )
        print(f"  ✅ PCA参数: n_components={model.n_components}")
        
    except Exception as e:
        print(f"  ❌ PCA参数测试失败: {e}")
    
    # 测试Q-Learning参数
    print("\n📊 测试Q-Learning参数...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'q_learning',
            learning_rate=0.2,
            discount_factor=0.95,
            epsilon=0.05
        )
        print(f"  ✅ Q-Learning参数: learning_rate={model.learning_rate}, discount_factor={model.discount_factor}, epsilon={model.epsilon}")
        
    except Exception as e:
        print(f"  ❌ Q-Learning参数测试失败: {e}")

def test_algorithm_training_with_different_params():
    """测试不同参数对算法性能的影响"""
    print("\n🎯 测试不同参数对算法性能的影响")
    print("=" * 50)
    
    # 创建测试数据
    X, y = make_classification(n_samples=200, n_features=4, n_classes=2, random_state=42)
    
    # 测试逻辑回归不同学习率
    print("\n📊 测试逻辑回归不同学习率...")
    learning_rates = [0.001, 0.01, 0.1]
    
    for lr in learning_rates:
        try:
            model = AlgorithmFactory.create_algorithm('logistic_regression', learning_rate=lr, max_iter=1000)
            model.fit(X, y)
            y_pred = model.predict(X)
            accuracy = np.mean(y_pred == y)
            print(f"  📈 学习率 {lr}: 准确率 {accuracy:.3f}")
        except Exception as e:
            print(f"  ❌ 学习率 {lr} 测试失败: {e}")
    
    # 测试KNN不同邻居数
    print("\n📊 测试KNN不同邻居数...")
    n_neighbors_list = [3, 5, 10, 20]
    
    for k in n_neighbors_list:
        try:
            model = AlgorithmFactory.create_algorithm('knn', n_neighbors=k)
            model.fit(X, y)
            y_pred = model.predict(X)
            accuracy = np.mean(y_pred == y)
            print(f"  📈 邻居数 {k}: 准确率 {accuracy:.3f}")
        except Exception as e:
            print(f"  ❌ 邻居数 {k} 测试失败: {e}")
    
    # 测试决策树不同深度
    print("\n📊 测试决策树不同深度...")
    depths = [3, 5, 10, 15]
    
    for depth in depths:
        try:
            model = AlgorithmFactory.create_algorithm('decision_tree', max_depth=depth)
            model.fit(X, y)
            y_pred = model.predict(X)
            accuracy = np.mean(y_pred == y)
            print(f"  📈 深度 {depth}: 准确率 {accuracy:.3f}")
        except Exception as e:
            print(f"  ❌ 深度 {depth} 测试失败: {e}")
    
    # 测试K-Means不同聚类数
    print("\n📊 测试K-Means不同聚类数...")
    X_cluster, y_cluster = make_blobs(n_samples=200, centers=3, random_state=42)
    n_clusters_list = [2, 3, 4, 5]
    
    for n_clusters in n_clusters_list:
        try:
            model = AlgorithmFactory.create_algorithm('kmeans', n_clusters=n_clusters)
            model.fit(X_cluster)
            labels = model.predict(X_cluster)
            n_unique = len(np.unique(labels))
            print(f"  📈 聚类数 {n_clusters}: 发现 {n_unique} 个聚类")
        except Exception as e:
            print(f"  ❌ 聚类数 {n_clusters} 测试失败: {e}")

def test_algorithm_info_api():
    """测试算法信息API"""
    print("\n📋 测试算法信息API")
    print("=" * 50)
    
    try:
        alg_info = AlgorithmFactory.get_algorithm_info()
        
        print(f"  📊 算法类别数: {len(alg_info)}")
        
        for category, subcategories in alg_info.items():
            print(f"\n  📂 {category}:")
            for subcategory, algorithms in subcategories.items():
                print(f"    📁 {subcategory}: {len(algorithms)} 个算法")
                
                for alg in algorithms:
                    print(f"      🔧 {alg['name']} ({alg['id']})")
                    
                    # 显示参数信息
                    hyperparams = alg.get('hyperparams', {})
                    if hyperparams:
                        print(f"        📝 参数:")
                        for param_name, param_config in hyperparams.items():
                            param_type = param_config.get('type', 'str')
                            default_val = param_config.get('default', 'N/A')
                            description = param_config.get('description', '')
                            help_text = param_config.get('help', '')
                            
                            print(f"          • {param_name} ({param_type}): {default_val}")
                            if description:
                                print(f"            📝 {description}")
                            if help_text:
                                print(f"            💡 {help_text}")
                    else:
                        print(f"        📝 无参数")
        
    except Exception as e:
        print(f"  ❌ 算法信息API测试失败: {e}")

def test_edge_cases():
    """测试边界情况"""
    print("\n⚠️ 测试边界情况")
    print("=" * 50)
    
    # 测试无效算法名称
    print("\n📊 测试无效算法名称...")
    try:
        model = AlgorithmFactory.create_algorithm('invalid_algorithm')
        print("  ❌ 应该抛出异常但没有")
    except ValueError as e:
        print(f"  ✅ 正确捕获异常: {e}")
    except Exception as e:
        print(f"  ❌ 意外异常: {e}")
    
    # 测试空参数
    print("\n📊 测试空参数...")
    try:
        model = AlgorithmFactory.create_algorithm('logistic_regression')
        print(f"  ✅ 空参数使用默认值: max_iter={model.max_iter}, learning_rate={model.learning_rate}")
    except Exception as e:
        print(f"  ❌ 空参数测试失败: {e}")
    
    # 测试无效参数类型
    print("\n📊 测试无效参数类型...")
    try:
        model = AlgorithmFactory.create_algorithm(
            'logistic_regression',
            max_iter="invalid_number",
            learning_rate="not_a_float"
        )
        print(f"  ✅ 无效参数类型处理: max_iter={model.max_iter}, learning_rate={model.learning_rate}")
    except Exception as e:
        print(f"  ❌ 无效参数类型测试失败: {e}")

def main():
    """主函数"""
    print("🚀 算法参数调整功能测试")
    print("=" * 60)
    
    # 测试参数验证
    test_parameter_validation()
    
    # 测试不同参数对性能的影响
    test_algorithm_training_with_different_params()
    
    # 测试算法信息API
    test_algorithm_info_api()
    
    # 测试边界情况
    test_edge_cases()
    
    print("\n🎉 所有测试完成！")

if __name__ == "__main__":
    main()
