#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoML 平台功能测试脚本
测试新增的数据集管理、模型训练和可视化功能
"""

import requests
import json
import time
from pathlib import Path

# API 基础URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """测试健康检查接口"""
    print("🔍 测试健康检查...")
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    print("✅ 健康检查通过")

def test_get_datasets():
    """测试获取数据集列表"""
    print("🔍 测试获取数据集列表...")
    response = requests.get(f"{BASE_URL}/datasets")
    assert response.status_code == 200
    datasets = response.json()
    print(f"✅ 找到 {len(datasets)} 个数据集:")
    for dataset_id, info in datasets.items():
        print(f"   - {info['name']} ({info['task_type']})")

def test_dataset_preview():
    """测试数据集预览"""
    print("🔍 测试数据集预览...")
    response = requests.get(f"{BASE_URL}/datasets/iris/preview")
    assert response.status_code == 200
    preview = response.json()
    print(f"✅ 数据集预览成功，形状: {preview['shape']}")
    print(f"   列名: {preview['columns'][:3]}...")

def test_get_algorithms():
    """测试获取算法列表"""
    print("🔍 测试获取算法列表...")
    response = requests.get(f"{BASE_URL}/algorithms")
    assert response.status_code == 200
    algorithms = response.json()
    
    print("✅ 可用算法:")
    for category, subcategories in algorithms.items():
        print(f"   {category}:")
        for subcategory, alg_list in subcategories.items():
            print(f"     {subcategory}: {len(alg_list)} 个算法")

def test_training_classification():
    """测试分类任务训练"""
    print("🔍 测试分类任务训练...")
    
    # 创建训练请求
    train_request = {
        "dataset_id": "iris",
        "features": ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"],
        "label": "Species",
        "split_ratios": {"train": 0.7, "val": 0.15, "test": 0.15},
        "algorithm": "logistic_regression",
        "hyperparams": {"max_iter": 1000, "C": 1.0},
        "random_seed": 42,
        "shuffle": True
    }
    
    # 开始训练
    response = requests.post(f"{BASE_URL}/train", json=train_request)
    assert response.status_code == 200
    training_data = response.json()
    training_id = training_data["training_id"]
    print(f"✅ 训练任务创建成功，ID: {training_id}")
    
    # 等待训练完成
    print("⏳ 等待训练完成...")
    while True:
        response = requests.get(f"{BASE_URL}/train/{training_id}/status")
        assert response.status_code == 200
        status = response.json()
        
        print(f"   状态: {status['status']}, 进度: {status['progress']:.1%}")
        
        if status['status'] == 'completed':
            print("✅ 训练完成!")
            print(f"   性能指标: {status['metrics']}")
            break
        elif status['status'] == 'failed':
            print(f"❌ 训练失败: {status['message']}")
            break
        
        time.sleep(1)
    
    # 获取可视化数据
    response = requests.get(f"{BASE_URL}/train/{training_id}/visual")
    assert response.status_code == 200
    visual_data = response.json()
    print(f"✅ 可视化数据获取成功，包含 {len(visual_data)} 个图表")

def test_training_clustering():
    """测试聚类任务训练"""
    print("🔍 测试聚类任务训练...")
    
    # 创建聚类训练请求
    train_request = {
        "dataset_id": "iris",
        "features": ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"],
        "label": "Species",  # 聚类任务中标签用于评估
        "split_ratios": {"train": 0.8, "val": 0.1, "test": 0.1},
        "algorithm": "kmeans",
        "hyperparams": {"n_clusters": 3},
        "random_seed": 42,
        "shuffle": True
    }
    
    # 开始训练
    response = requests.post(f"{BASE_URL}/train", json=train_request)
    assert response.status_code == 200
    training_data = response.json()
    training_id = training_data["training_id"]
    print(f"✅ 聚类训练任务创建成功，ID: {training_id}")
    
    # 等待训练完成
    print("⏳ 等待聚类训练完成...")
    while True:
        response = requests.get(f"{BASE_URL}/train/{training_id}/status")
        assert response.status_code == 200
        status = response.json()
        
        if status['status'] == 'completed':
            print("✅ 聚类训练完成!")
            print(f"   轮廓系数: {status['metrics'].get('silhouette_score', 'N/A')}")
            break
        elif status['status'] == 'failed':
            print(f"❌ 聚类训练失败: {status['message']}")
            break
        
        time.sleep(1)

def test_training_reinforcement_learning():
    """测试强化学习训练"""
    print("🔍 测试强化学习训练...")
    
    # 创建强化学习训练请求
    train_request = {
        "dataset_id": "iris",
        "features": ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"],
        "label": "Species",
        "split_ratios": {"train": 0.8, "val": 0.1, "test": 0.1},
        "algorithm": "q_learning",
        "hyperparams": {
            "learning_rate": 0.1,
            "discount_factor": 0.9,
            "epsilon": 0.1
        },
        "random_seed": 42,
        "shuffle": True
    }
    
    # 开始训练
    response = requests.post(f"{BASE_URL}/train", json=train_request)
    assert response.status_code == 200
    training_data = response.json()
    training_id = training_data["training_id"]
    print(f"✅ 强化学习训练任务创建成功，ID: {training_id}")
    
    # 等待训练完成
    print("⏳ 等待强化学习训练完成...")
    while True:
        response = requests.get(f"{BASE_URL}/train/{training_id}/status")
        assert response.status_code == 200
        status = response.json()
        
        if status['status'] == 'completed':
            print("✅ 强化学习训练完成!")
            metrics = status['metrics']
            print(f"   总奖励: {metrics.get('total_rewards', 'N/A')}")
            print(f"   平均奖励: {metrics.get('avg_reward', 'N/A')}")
            break
        elif status['status'] == 'failed':
            print(f"❌ 强化学习训练失败: {status['message']}")
            break
        
        time.sleep(1)

def main():
    """主测试函数"""
    print("🚀 开始 AutoML 平台功能测试")
    print("=" * 50)
    
    try:
        # 基础功能测试
        test_health_check()
        test_get_datasets()
        test_dataset_preview()
        test_get_algorithms()
        
        print("\n" + "=" * 50)
        print("🧪 开始模型训练测试")
        
        # 模型训练测试
        test_training_classification()
        test_training_clustering()
        test_training_reinforcement_learning()
        
        print("\n" + "=" * 50)
        print("🎉 所有测试通过！AutoML 平台功能正常")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
