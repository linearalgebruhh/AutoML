from fastapi import APIRouter
from typing import Dict, List
from app.algorithms_custom import AlgorithmFactory

router = APIRouter()

@router.get("/")
async def get_available_algorithms():
    """获取所有可用的算法列表"""
    # 使用自定义算法工厂获取算法信息
    custom_algorithms = AlgorithmFactory.get_algorithm_info()
    
    # 补充sklearn算法信息
    sklearn_algorithms = {
        "supervised_learning": {
            "classification": [
                {
                    "id": "svr",
                    "name": "支持向量回归",
                    "description": "sklearn支持向量回归",
                    "hyperparams": {
                        "C": {"type": "float", "default": 1.0, "min": 0.01, "max": 100.0},
                        "kernel": {"type": "str", "default": "rbf", "options": ["linear", "poly", "rbf", "sigmoid"]}
                    }
                },
                {
                    "id": "knn_regressor",
                    "name": "K近邻回归",
                    "description": "sklearn K近邻回归",
                    "hyperparams": {
                        "n_neighbors": {"type": "int", "default": 5, "min": 1, "max": 50}
                    }
                },
                {
                    "id": "decision_tree_regressor",
                    "name": "决策树回归",
                    "description": "sklearn决策树回归",
                    "hyperparams": {
                        "max_depth": {"type": "int", "default": None, "min": 1, "max": 50}
                    }
                },
                {
                    "id": "random_forest_regressor",
                    "name": "随机森林回归",
                    "description": "sklearn随机森林回归",
                    "hyperparams": {
                        "n_estimators": {"type": "int", "default": 100, "min": 10, "max": 1000}
                    }
                },
                {
                    "id": "gradient_boosting_regressor",
                    "name": "梯度提升回归",
                    "description": "sklearn梯度提升回归",
                    "hyperparams": {
                        "n_estimators": {"type": "int", "default": 100, "min": 10, "max": 1000},
                        "learning_rate": {"type": "float", "default": 0.1, "min": 0.01, "max": 1.0}
                    }
                }
            ]
        },
        "unsupervised_learning": {
            "clustering": [
                {
                    "id": "dbscan",
                    "name": "DBSCAN聚类",
                    "description": "sklearn基于密度的聚类算法",
                    "hyperparams": {
                        "eps": {"type": "float", "default": 0.5, "min": 0.1, "max": 2.0},
                        "min_samples": {"type": "int", "default": 5, "min": 2, "max": 50}
                    }
                }
            ]
        },
        "reinforcement_learning": {
            "rl_algorithms": [
                {
                    "id": "dqn",
                    "name": "深度Q网络",
                    "description": "简化的深度Q网络实现",
                    "hyperparams": {
                        "learning_rate": {"type": "float", "default": 0.001, "min": 0.0001, "max": 0.1},
                        "discount_factor": {"type": "float", "default": 0.95, "min": 0.1, "max": 1.0},
                        "epsilon": {"type": "float", "default": 0.1, "min": 0.01, "max": 1.0}
                    }
                }
            ]
        }
    }
    
    # 合并自定义算法和sklearn算法
    algorithms = custom_algorithms.copy()
    
    # 补充sklearn算法到相应类别
    for category, subcategories in sklearn_algorithms.items():
        if category not in algorithms:
            algorithms[category] = {}
        for subcategory, alg_list in subcategories.items():
            if subcategory not in algorithms[category]:
                algorithms[category][subcategory] = []
            algorithms[category][subcategory].extend(alg_list)
    
    # 添加算法类型标识，便于前端区分
    for category, subcategories in algorithms.items():
        for subcategory, alg_list in subcategories.items():
            for alg in alg_list:
                if "手写" in alg.get("description", "") or "自定义" in alg.get("description", ""):
                    alg["is_custom"] = True
                else:
                    alg["is_custom"] = False
    
    return algorithms
