#!/usr/bin/env python3
"""
测试后端算法API
"""

import requests
import json

def test_algorithms_api():
    """测试算法API"""
    
    print("测试后端算法API")
    print("="*50)
    
    try:
        # 测试获取算法列表
        response = requests.get('http://localhost:8000/api/algorithms')
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 算法API响应成功")
            print(f"响应状态码: {response.status_code}")
            
            # 分析算法结构
            total_algorithms = 0
            for category, subcategories in data.items():
                print(f"\n📁 {category}:")
                for subcategory, algorithms in subcategories.items():
                    if isinstance(algorithms, list):
                        print(f"  📂 {subcategory}: {len(algorithms)} 个算法")
                        total_algorithms += len(algorithms)
                        
                        # 显示前几个算法
                        for i, alg in enumerate(algorithms[:3]):
                            print(f"    - {alg.get('name', 'Unknown')} ({alg.get('id', 'unknown')})")
                        if len(algorithms) > 3:
                            print(f"    ... 还有 {len(algorithms) - 3} 个算法")
            
            print(f"\n📊 总计: {total_algorithms} 个算法")
            
            # 检查手写算法是否存在
            print("\n🔍 检查手写算法:")
            hand_written_algorithms = [
                'linear_regression', 'logistic_regression', 'svm', 'knn',
                'decision_tree', 'random_forest', 'naive_bayes', 'gradient_boosting',
                'kmeans', 'pca', 'q_learning'
            ]
            
            found_algorithms = []
            for category, subcategories in data.items():
                for subcategory, algorithms in subcategories.items():
                    if isinstance(algorithms, list):
                        for alg in algorithms:
                            if alg.get('id') in hand_written_algorithms:
                                found_algorithms.append(alg.get('id'))
            
            print(f"找到的手写算法: {found_algorithms}")
            print(f"缺失的手写算法: {set(hand_written_algorithms) - set(found_algorithms)}")
            
            # 检查算法超参数
            print("\n⚙️ 检查算法超参数:")
            for category, subcategories in data.items():
                for subcategory, algorithms in subcategories.items():
                    if isinstance(algorithms, list):
                        for alg in algorithms:
                            if alg.get('id') in ['logistic_regression', 'svm', 'kmeans']:
                                print(f"  {alg.get('name')} ({alg.get('id')}):")
                                hyperparams = alg.get('hyperparams', {})
                                for param, config in hyperparams.items():
                                    print(f"    - {param}: {config.get('type')} (默认: {config.get('default')})")
            
        else:
            print(f"❌ API响应失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务器")
        print("请确保后端服务器正在运行 (python -m uvicorn main:app --reload)")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_algorithms_api()
