#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自定义机器学习算法实现模块
手写实现十个核心机器学习算法，支持训练、预测和可视化数据生成
"""

import numpy as np
import math
from typing import Dict, List, Tuple, Optional, Any
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class BaseAlgorithm(ABC):
    """算法基类"""
    
    def __init__(self, **hyperparams):
        self.hyperparams = hyperparams
        self.is_fitted = False
        
    @abstractmethod
    def fit(self, X: np.ndarray, y: np.ndarray = None) -> 'BaseAlgorithm':
        """训练模型"""
        pass
        
    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        pass
        
    def get_visualization_data(self, X: np.ndarray, y: np.ndarray = None) -> Dict[str, Any]:
        """获取可视化数据"""
        return {}
    
    def fit_with_history(self, X: np.ndarray, y: np.ndarray = None, epochs: int = 100) -> Dict[str, Any]:
        """训练模型并返回训练历史"""
        # 默认实现：调用fit方法，返回空的训练历史
        self.fit(X, y)
        return {
            'epochs': epochs,
            'train_loss': [],
            'val_loss': [],
            'train_accuracy': [],
            'val_accuracy': [],
            'train_f1': [],
            'train_precision': [],
            'train_recall': []
        }

# ==================== 监督学习算法 ====================

class CustomLinearRegression(BaseAlgorithm):
    """手写线性回归算法"""
    
    def __init__(self, **hyperparams):
        super().__init__(**hyperparams)
        self.weights = None
        self.bias = None
        self.feature_names = None
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomLinearRegression':
        """使用最小二乘法训练线性回归模型"""
        X = np.array(X)
        y = np.array(y).reshape(-1, 1)
        
        # 添加偏置项
        X_with_bias = np.column_stack([np.ones(X.shape[0]), X])
        
        # 最小二乘法: w = (X^T X)^(-1) X^T y
        try:
            XTX_inv = np.linalg.inv(X_with_bias.T @ X_with_bias)
            weights = XTX_inv @ X_with_bias.T @ y
            
            self.bias = weights[0, 0]
            self.weights = weights[1:, 0]
            self.is_fitted = True
            
        except np.linalg.LinAlgError:
            # 如果矩阵不可逆，使用伪逆
            weights = np.linalg.pinv(X_with_bias) @ y
            self.bias = weights[0, 0]
            self.weights = weights[1:, 0]
            self.is_fitted = True
            
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        return X @ self.weights + self.bias
        
    def get_visualization_data(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """获取线性回归可视化数据"""
        if not self.is_fitted:
            return {}
            
        y_pred = self.predict(X)
        
        return {
            'scatter': {
                'points': [
                    {'x': float(y[i]), 'y': float(y_pred[i]), 'type': 'prediction'}
                    for i in range(len(y))
                ]
            },
            'coefficients': {
                'weights': [float(w) for w in self.weights],
                'bias': float(self.bias)
            }
        }

class CustomSVM(BaseAlgorithm):
    """手写支持向量机算法（简化版）"""
    
    def __init__(self, C: float = 1.0, kernel: str = 'linear', **hyperparams):
        super().__init__(**hyperparams)
        self.C = C
        self.kernel = kernel
        self.support_vectors = None
        self.support_vector_labels = None
        self.dual_coef = None
        self.intercept = None
        
    def _linear_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        """线性核函数"""
        return X1 @ X2.T
        
    def _rbf_kernel(self, X1: np.ndarray, X2: np.ndarray, gamma: float = 1.0) -> np.ndarray:
        """RBF核函数"""
        dist = np.sum(X1**2, axis=1)[:, np.newaxis] + np.sum(X2**2, axis=1)[np.newaxis, :] - 2 * X1 @ X2.T
        return np.exp(-gamma * dist)
        
    def _kernel_function(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        """核函数"""
        if self.kernel == 'linear':
            return self._linear_kernel(X1, X2)
        elif self.kernel == 'rbf':
            return self._rbf_kernel(X1, X2)
        else:
            return self._linear_kernel(X1, X2)
            
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomSVM':
        """训练SVM模型（简化实现）"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息（用于predict_proba和ROC曲线）
        self.classes_ = np.unique(y)
        
        # 关键修复：确保标签是-1/1格式（感知机算法需要）
        unique_labels = np.unique(y)
        if len(unique_labels) == 2:
            # 将0/1映射为-1/1
            if np.all(np.isin(unique_labels, [0, 1])):
                y_mapped = np.where(y == 0, -1, 1)
            elif np.all(np.isin(unique_labels, [-1, 1])):
                y_mapped = y
            else:
                # 其他情况：将较小的标签映射为-1，较大的映射为1
                y_mapped = np.where(y == unique_labels[0], -1, 1)
        else:
            # 多分类：暂时使用二分类的方式处理
            y_mapped = np.where(y == unique_labels[0], -1, 1)
        
        # 保存原始标签映射信息，用于后续预测
        self.label_mapping_ = {1: unique_labels[1] if len(unique_labels) == 2 else unique_labels[-1], 
                               -1: unique_labels[0]}
        
        # 简化的SVM实现：使用感知机算法
        n_samples, n_features = X.shape
        
        # 初始化权重
        self.weights = np.zeros(n_features)
        self.bias = 0
        
        # 感知机训练（使用-1/1标签）
        # 关键修复：添加学习率和最大迭代限制，防止过拟合
        learning_rate = 0.01  # 添加学习率，避免权重过大
        max_iterations = min(1000, n_samples * 10)  # 限制最大迭代次数
        
        for epoch in range(max_iterations):
            converged = True
            for i in range(n_samples):
                prediction = np.sign(np.dot(X[i], self.weights) + self.bias)
                if prediction != y_mapped[i]:
                    # 使用学习率更新权重，避免权重过大
                    self.weights += learning_rate * y_mapped[i] * X[i]
                    self.bias += learning_rate * y_mapped[i]
                    converged = False
                    
            if converged:
                logger.info(f"SVM训练在第{epoch}轮收敛")
                break
            
            # 防止权重过大（L2正则化的效果）
            weight_norm = np.linalg.norm(self.weights)
            if weight_norm > 1000:  # 如果权重大于1000，进行缩放
                self.weights = self.weights / weight_norm * 1000
                logger.warning(f"SVM权重过大({weight_norm:.2f})，已缩放")
                
        self.is_fitted = True
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = np.dot(X, self.weights) + self.bias
        # 将-1映射到0，保持1为1，用于二分类任务
        # 这样确保预测结果与训练标签（0和1）一致
        sign_predictions = np.sign(predictions)
        # 将-1转换为0，+1保持为1
        return (sign_predictions > 0).astype(int)
    
    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """返回决策函数值（用于SVM）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        return np.dot(X, self.weights) + self.bias
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测概率（使用决策函数的距离作为概率估计）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        decision_scores = self.decision_function(X)
        
        # 使用sigmoid函数将决策函数值转换为概率
        # 使用较大的缩放因子使概率更接近0或1
        # 防止溢出
        decision_scores = np.clip(decision_scores * 2, -500, 500)
        proba_positive = 1 / (1 + np.exp(-decision_scores))
        
        proba_negative = 1 - proba_positive
        return np.column_stack([proba_negative, proba_positive])

class CustomKNN(BaseAlgorithm):
    """手写K近邻算法"""
    
    def __init__(self, n_neighbors: int = 5, **hyperparams):
        super().__init__(**hyperparams)
        self.n_neighbors = n_neighbors
        self.X_train = None
        self.y_train = None
        
    def _euclidean_distance(self, x1: np.ndarray, x2: np.ndarray) -> float:
        """计算欧几里得距离"""
        return np.sqrt(np.sum((x1 - x2) ** 2))
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomKNN':
        """训练KNN模型（存储训练数据）"""
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        self.is_fitted = True
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = []
        
        for x in X:
            # 计算与所有训练样本的距离
            distances = [self._euclidean_distance(x, x_train) for x_train in self.X_train]
            
            # 找到最近的k个邻居
            k_indices = np.argsort(distances)[:self.n_neighbors]
            k_labels = self.y_train[k_indices]
            
            # 投票决定预测结果
            if len(k_labels) > 0:
                # 对于分类任务
                unique_labels, counts = np.unique(k_labels, return_counts=True)
                prediction = unique_labels[np.argmax(counts)]
            else:
                # 对于回归任务
                prediction = np.mean(k_labels)
                
            predictions.append(prediction)
            
        return np.array(predictions)

class CustomLogisticRegression(BaseAlgorithm):
    """手写逻辑回归算法"""
    
    def __init__(self, max_iter: int = 1000, learning_rate: float = 0.01, l2_reg: float = 0.01, **hyperparams):
        super().__init__(**hyperparams)
        self.max_iter = max_iter
        self.learning_rate = learning_rate
        self.l2_reg = l2_reg  # L2正则化系数，防止过拟合
        self.weights = None
        self.bias = None
        
    def _sigmoid(self, z: np.ndarray) -> np.ndarray:
        """Sigmoid激活函数"""
        # 防止溢出
        z = np.clip(z, -500, 500)
        return 1 / (1 + np.exp(-z))
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomLogisticRegression':
        """训练逻辑回归模型"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息（用于predict_proba和ROC曲线）
        self.classes_ = np.unique(y)
        
        n_samples, n_features = X.shape
        
        # 初始化权重和偏置
        self.weights = np.zeros(n_features)
        self.bias = 0
        
        # 梯度下降
        for iteration in range(self.max_iter):
            # 前向传播
            linear_pred = np.dot(X, self.weights) + self.bias
            predictions = self._sigmoid(linear_pred)
            
            # 计算损失（交叉熵 + L2正则化）
            cost = -np.mean(y * np.log(predictions + 1e-15) + (1 - y) * np.log(1 - predictions + 1e-15))
            # 添加L2正则化项
            l2_penalty = self.l2_reg * np.sum(self.weights ** 2) / (2 * n_samples)
            cost += l2_penalty
            
            # 计算梯度（包含L2正则化项）
            dw = (1 / n_samples) * np.dot(X.T, (predictions - y)) + (self.l2_reg / n_samples) * self.weights
            db = (1 / n_samples) * np.sum(predictions - y)
            
            # 更新参数
            self.weights -= self.learning_rate * dw
            self.bias -= self.learning_rate * db
            
            # 改进的早停条件：更严格的收敛标准，避免过早停止
            # 移除过于激进的早停条件，让模型完整训练
            # 早停应该基于验证集，而不是训练损失
                
        self.is_fitted = True
        return self
    
    def fit_with_history(self, X: np.ndarray, y: np.ndarray, epochs: int = 100, X_val=None, y_val=None) -> Dict[str, Any]:
        """训练逻辑回归模型并返回训练历史（支持验证集）"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息（用于predict_proba和ROC曲线）
        self.classes_ = np.unique(y)
        
        n_samples, n_features = X.shape
        
        # 初始化权重和偏置
        self.weights = np.zeros(n_features)
        self.bias = 0
        
        # 训练历史记录
        train_losses = []
        val_losses = []
        train_accuracies = []
        val_accuracies = []
        train_f1_scores = []
        train_precisions = []
        train_recalls = []
        
        # 早停相关变量
        best_val_loss = float('inf')
        patience = 10  # 早停耐心值
        patience_counter = 0
        
        # 梯度下降训练
        for epoch in range(epochs):
            # 前向传播
            linear_pred = np.dot(X, self.weights) + self.bias
            predictions = self._sigmoid(linear_pred)
            
            # 计算训练损失（交叉熵 + L2正则化）
            cost = -np.mean(y * np.log(predictions + 1e-15) + (1 - y) * np.log(1 - predictions + 1e-15))
            l2_penalty = self.l2_reg * np.sum(self.weights ** 2) / (2 * n_samples)
            cost += l2_penalty
            train_losses.append(float(cost))
            
            # 计算训练准确率
            y_pred_binary = (predictions > 0.5).astype(int)
            accuracy = np.mean(y_pred_binary == y)
            train_accuracies.append(float(accuracy))
            
            # 计算验证集损失和准确率（如果提供验证集）
            if X_val is not None and y_val is not None:
                val_linear_pred = np.dot(X_val, self.weights) + self.bias
                val_predictions = self._sigmoid(val_linear_pred)
                val_cost = -np.mean(y_val * np.log(val_predictions + 1e-15) + (1 - y_val) * np.log(1 - val_predictions + 1e-15))
                val_l2_penalty = self.l2_reg * np.sum(self.weights ** 2) / (2 * len(y_val))
                val_cost += val_l2_penalty
                val_losses.append(float(val_cost))
                
                val_pred_binary = (val_predictions > 0.5).astype(int)
                val_accuracy = np.mean(val_pred_binary == y_val)
                val_accuracies.append(float(val_accuracy))
                
                # 早停检查：如果验证损失不再下降，提前停止
                if val_cost < best_val_loss:
                    best_val_loss = val_cost
                    patience_counter = 0
                else:
                    patience_counter += 1
                    if patience_counter >= patience and epoch > 20:  # 至少训练20轮
                        logger.info(f"早停触发：验证损失不再下降，在第{epoch}轮停止")
                        break
            else:
                val_losses.append(0.0)
                val_accuracies.append(0.0)
            
            # 计算F1-score, Precision, Recall（基于训练集）
            if len(np.unique(y)) == 2:  # 二分类
                tp = np.sum((y_pred_binary == 1) & (y == 1))
                fp = np.sum((y_pred_binary == 1) & (y == 0))
                fn = np.sum((y_pred_binary == 0) & (y == 1))
                
                precision = tp / (tp + fp) if (tp + fp) > 0 else 0
                recall = tp / (tp + fn) if (tp + fn) > 0 else 0
                f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
                
                train_precisions.append(float(precision))
                train_recalls.append(float(recall))
                train_f1_scores.append(float(f1))
            else:
                train_precisions.append(0.0)
                train_recalls.append(0.0)
                train_f1_scores.append(0.0)
            
            # 计算梯度（包含L2正则化）
            dw = (1 / n_samples) * np.dot(X.T, (predictions - y)) + (self.l2_reg / n_samples) * self.weights
            db = (1 / n_samples) * np.sum(predictions - y)
            
            # 更新权重和偏置
            self.weights -= self.learning_rate * dw
            self.bias -= self.learning_rate * db
            
        self.is_fitted = True
        
        return {
            'epochs': len(train_losses),  # 实际训练的轮数（可能因为早停而少于epochs）
            'train_loss': train_losses,
            'val_loss': val_losses,  # 验证损失（如果有验证集）
            'train_accuracy': train_accuracies,
            'val_accuracy': val_accuracies,  # 验证准确率（如果有验证集）
            'train_f1': train_f1_scores,
            'train_precision': train_precisions,
            'train_recall': train_recalls
        }
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        linear_pred = np.dot(X, self.weights) + self.bias
        predictions = self._sigmoid(linear_pred)
        return (predictions > 0.5).astype(int)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测概率（返回每个类别的概率，顺序与classes_一致）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        linear_pred = np.dot(X, self.weights) + self.bias
        proba_positive = self._sigmoid(linear_pred)
        
        # 确保classes_已设置
        if not hasattr(self, 'classes_') or self.classes_ is None:
            self.classes_ = np.array([0, 1])  # 默认值
        
        # 根据classes_的顺序返回概率
        # 如果classes_是[0, 1]，返回[P(0), P(1)]
        # 如果classes_是[1, 0]，返回[P(1), P(0)]
        classes_arr = np.array(self.classes_)
        if len(classes_arr) == 2:
            # 找到类别0和1在classes_中的位置
            idx_0 = np.where(classes_arr == 0)[0]
            idx_1 = np.where(classes_arr == 1)[0]
            
            if len(idx_0) > 0 and len(idx_1) > 0:
                # 构建概率矩阵，按照classes_的顺序
                proba_matrix = np.zeros((len(X), len(classes_arr)))
                proba_matrix[:, idx_0[0]] = 1 - proba_positive  # P(0)
                proba_matrix[:, idx_1[0]] = proba_positive      # P(1)
                return proba_matrix
            else:
                # 如果classes_中没有0或1，使用默认顺序
                proba_negative = 1 - proba_positive
                return np.column_stack([proba_negative, proba_positive])
        else:
            # 多分类情况（虽然逻辑回归通常用于二分类）
            proba_negative = 1 - proba_positive
            return np.column_stack([proba_negative, proba_positive])

class CustomDecisionTree(BaseAlgorithm):
    """手写决策树算法"""
    
    def __init__(self, max_depth: int = None, min_samples_split: int = None, min_samples_leaf: int = None, **hyperparams):
        super().__init__(**hyperparams)
        # 关键修复：设置合理的默认参数，防止过拟合
        # 如果max_depth为None，根据特征数量设置合理的默认值
        if max_depth is None:
            # 默认深度限制：log2(样本数) 或 10，取较小值
            # 这样可以防止树过度生长
            self.max_depth = None  # 在fit时根据数据动态设置
        else:
            self.max_depth = max_depth
        
        # 关键修复：设置合理的min_samples_split默认值
        if min_samples_split is None:
            # 默认值：至少2个样本，但可以根据数据调整
            self.min_samples_split = 2
        else:
            self.min_samples_split = max(2, min_samples_split)  # 至少2个样本
        
        # 关键修复：设置合理的min_samples_leaf默认值
        if min_samples_leaf is None:
            # 默认值：至少1个样本，但建议至少2-5个
            self.min_samples_leaf = 1
        else:
            self.min_samples_leaf = max(1, min_samples_leaf)  # 至少1个样本
        
        self.tree = None
        
    def _gini_impurity(self, y: np.ndarray) -> float:
        """计算基尼不纯度"""
        if len(y) == 0:
            return 0
        unique_labels, counts = np.unique(y, return_counts=True)
        probabilities = counts / len(y)
        return 1 - np.sum(probabilities ** 2)
        
    def _split_data(self, X: np.ndarray, y: np.ndarray, feature_idx: int, threshold: float) -> Tuple:
        """分割数据"""
        left_mask = X[:, feature_idx] <= threshold
        right_mask = ~left_mask
        
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        
        return (X_left, y_left), (X_right, y_right)
        
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple:
        """找到最佳分割点"""
        best_gini = float('inf')
        best_feature = None
        best_threshold = None
        
        n_features = X.shape[1]
        
        for feature_idx in range(n_features):
            unique_values = np.unique(X[:, feature_idx])
            
            for threshold in unique_values:
                (X_left, y_left), (X_right, y_right) = self._split_data(X, y, feature_idx, threshold)
                
                if len(y_left) == 0 or len(y_right) == 0:
                    continue
                    
                # 计算加权基尼不纯度
                left_gini = self._gini_impurity(y_left)
                right_gini = self._gini_impurity(y_right)
                weighted_gini = (len(y_left) * left_gini + len(y_right) * right_gini) / len(y)
                
                if weighted_gini < best_gini:
                    best_gini = weighted_gini
                    best_feature = feature_idx
                    best_threshold = threshold
                    
        return best_feature, best_threshold
        
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int = 0) -> Dict:
        """构建决策树"""
        # 计算当前节点的类别分布
        unique_labels, counts = np.unique(y, return_counts=True)
        class_distribution = dict(zip(unique_labels, counts / len(y)))
        
        # 停止条件（增强正则化）
        if (self.max_depth is not None and depth >= self.max_depth) or \
           len(y) < self.min_samples_split or \
           len(unique_labels) == 1:
            return {
                'leaf': True, 
                'value': unique_labels[np.argmax(counts)],  # majority class
                'class_distribution': class_distribution,  # 存储类别分布
                'total_samples': len(y)  # 存储样本数量
            }
        
        # 找到最佳分割
        best_feature, best_threshold = self._find_best_split(X, y)
        
        if best_feature is None:
            return {
                'leaf': True, 
                'value': unique_labels[np.argmax(counts)],
                'class_distribution': class_distribution,
                'total_samples': len(y)
            }
        
        # 分割数据
        (X_left, y_left), (X_right, y_right) = self._split_data(X, y, best_feature, best_threshold)
        
        # 关键修复：检查分割后的子节点是否满足min_samples_leaf要求
        # 如果分割后任一子节点样本数少于min_samples_leaf，停止分裂
        if len(y_left) < self.min_samples_leaf or len(y_right) < self.min_samples_leaf:
            return {
                'leaf': True, 
                'value': unique_labels[np.argmax(counts)],
                'class_distribution': class_distribution,
                'total_samples': len(y)
            }
        
        # 递归构建子树
        left_tree = self._build_tree(X_left, y_left, depth + 1)
        right_tree = self._build_tree(X_right, y_right, depth + 1)
        
        return {
            'leaf': False,
            'feature': best_feature,
            'threshold': best_threshold,
            'left': left_tree,
            'right': right_tree
        }
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomDecisionTree':
        """训练决策树"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息用于predict_proba
        self.classes_ = np.unique(y)
        
        # 关键修复：如果max_depth为None，设置合理的默认值防止过拟合
        if self.max_depth is None:
            # 根据样本数量和特征数量设置合理的默认深度
            n_samples = len(X)
            # 使用log2(样本数)作为参考，但限制在5-15之间
            suggested_depth = max(3, min(10, int(np.log2(n_samples)) + 1))
            self.max_depth = suggested_depth
            logger.info(f"决策树max_depth设置为None，自动设置为{suggested_depth}（防止过拟合）")
        
        # 关键修复：根据数据规模动态调整min_samples_split和min_samples_leaf
        n_samples = len(X)
        if n_samples > 100:
            # 对于大数据集，增加最小样本数要求
            if self.min_samples_split < 5:
                self.min_samples_split = max(5, int(n_samples * 0.01))  # 至少1%的样本
                logger.info(f"决策树min_samples_split调整为{self.min_samples_split}（防止过拟合）")
            if self.min_samples_leaf < 2:
                self.min_samples_leaf = max(2, int(n_samples * 0.005))  # 至少0.5%的样本
                logger.info(f"决策树min_samples_leaf调整为{self.min_samples_leaf}（防止过拟合）")
        
        self.tree = self._build_tree(X, y)
        self.is_fitted = True
        return self
        
    def _predict_sample(self, x: np.ndarray, tree: Dict) -> int:
        """预测单个样本"""
        if tree['leaf']:
            return tree['value']
            
        if x[tree['feature']] <= tree['threshold']:
            return self._predict_sample(x, tree['left'])
        else:
            return self._predict_sample(x, tree['right'])
            
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = [self._predict_sample(x, self.tree) for x in X]
        return np.array(predictions)
    
    def _predict_sample_proba(self, x: np.ndarray, tree: Dict) -> Dict:
        """预测单个样本并返回类别分布"""
        if tree['leaf']:
            return tree.get('class_distribution', {tree['value']: 1.0})
            
        if x[tree['feature']] <= tree['threshold']:
            return self._predict_sample_proba(x, tree['left'])
        else:
            return self._predict_sample_proba(x, tree['right'])
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测概率（基于叶节点中的类别分布）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        probabilities = []
        
        # 确保classes_已设置
        if not hasattr(self, 'classes_') or self.classes_ is None:
            # 从树的叶节点中收集所有类别
            all_classes = set()
            self._collect_all_classes(self.tree, all_classes)
            self.classes_ = np.array(sorted(all_classes))
            if len(self.classes_) == 0:
                # 如果无法收集类别，使用默认值
                self.classes_ = np.array([0, 1])
        
        n_classes = len(self.classes_)
        
        for x in X:
            # 获取叶节点中的类别分布
            class_dist = self._predict_sample_proba(x, self.tree)
            
            # 构建概率向量
            prob = [0.0] * n_classes
            for i, class_label in enumerate(self.classes_):
                if class_label in class_dist:
                    prob[i] = class_dist[class_label]
                else:
                    prob[i] = 0.0
            
            # 确保概率和为1（归一化）
            prob_sum = sum(prob)
            if prob_sum > 0:
                prob = [p / prob_sum for p in prob]
            else:
                # 如果所有概率为0，使用均匀分布
                prob = [1.0 / n_classes] * n_classes
            
            probabilities.append(prob)
        
        return np.array(probabilities)
    
    def _collect_all_classes(self, tree: Dict, all_classes: set):
        """收集树中所有出现的类别"""
        if tree['leaf']:
            class_dist = tree.get('class_distribution', {tree['value']: 1.0})
            all_classes.update(class_dist.keys())
        else:
            self._collect_all_classes(tree['left'], all_classes)
            self._collect_all_classes(tree['right'], all_classes)
    
    def _get_all_leaf_values(self, tree: Dict) -> list:
        """获取树中所有叶节点的值"""
        values = []
        if tree['leaf']:
            values.append(tree['value'])
        else:
            values.extend(self._get_all_leaf_values(tree['left']))
            values.extend(self._get_all_leaf_values(tree['right']))
        return values

class CustomRandomForest(BaseAlgorithm):
    """手写随机森林算法"""
    
    def __init__(self, n_estimators: int = 100, max_depth: int = None, **hyperparams):
        super().__init__(**hyperparams)
        self.n_estimators = n_estimators
        # 关键修复：设置合理的默认max_depth，防止过拟合
        # 随机森林中每棵树应该比单独决策树更浅
        if max_depth is None:
            # 随机森林的默认深度应该更保守，通常在5-10之间
            self.max_depth = 8  # 默认值，防止过拟合
        else:
            self.max_depth = max_depth
        self.trees = []
        
    def _bootstrap_sample(self, X: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Bootstrap采样"""
        n_samples = X.shape[0]
        indices = np.random.choice(n_samples, n_samples, replace=True)
        return X[indices], y[indices]
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomRandomForest':
        """训练随机森林"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息（用于predict_proba和ROC曲线）
        self.classes_ = np.unique(y)
        
        self.trees = []
        
        for i in range(self.n_estimators):
            # Bootstrap采样
            X_bootstrap, y_bootstrap = self._bootstrap_sample(X, y)
            
            # 创建决策树
            tree = CustomDecisionTree(max_depth=self.max_depth)
            tree.fit(X_bootstrap, y_bootstrap)
            
            self.trees.append(tree)
            
        self.is_fitted = True
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = []
        
        for x in X:
            tree_predictions = [tree.predict([x])[0] for tree in self.trees]
            # 投票决定最终预测
            unique_labels, counts = np.unique(tree_predictions, return_counts=True)
            final_prediction = unique_labels[np.argmax(counts)]
            predictions.append(final_prediction)
            
        return np.array(predictions)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """预测概率（基于所有树的概率预测的平均值）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        
        # 获取所有可能的类别
        if not hasattr(self, 'classes_') or self.classes_ is None:
            # 从所有树的classes_中推断类别
            all_classes = set()
            for tree in self.trees:
                if hasattr(tree, 'classes_') and tree.classes_ is not None:
                    all_classes.update(tree.classes_)
            if len(all_classes) == 0:
                # 如果无法从树中获取，使用默认值
                all_classes = {0, 1}  # 假设二分类
            self.classes_ = np.array(sorted(all_classes))
        
        n_classes = len(self.classes_)
        n_samples = X.shape[0]
        
        # 关键修复：使用所有树的predict_proba的平均值，而不是硬预测的投票
        all_tree_probas = []
        for tree in self.trees:
            try:
                tree_proba = tree.predict_proba(X)
                # 确保概率矩阵的列数与classes_一致
                if tree_proba.shape[1] == n_classes:
                    all_tree_probas.append(tree_proba)
                else:
                    # 如果列数不一致，尝试映射
                    if hasattr(tree, 'classes_') and tree.classes_ is not None:
                        # 创建映射矩阵
                        mapped_proba = np.zeros((n_samples, n_classes))
                        for i, class_label in enumerate(tree.classes_):
                            if class_label in self.classes_:
                                target_idx = np.where(self.classes_ == class_label)[0][0]
                                mapped_proba[:, target_idx] = tree_proba[:, i]
                        all_tree_probas.append(mapped_proba)
                    else:
                        # 如果无法映射，使用投票方式作为后备
                        tree_preds = tree.predict(X)
                        vote_proba = np.zeros((n_samples, n_classes))
                        for j, pred in enumerate(tree_preds):
                            pred_idx = np.where(self.classes_ == pred)[0]
                            if len(pred_idx) > 0:
                                vote_proba[j, pred_idx[0]] = 1.0
                        all_tree_probas.append(vote_proba)
            except Exception as e:
                # 如果树没有predict_proba或出错，使用硬预测作为后备
                tree_preds = tree.predict(X)
                vote_proba = np.zeros((n_samples, n_classes))
                for j, pred in enumerate(tree_preds):
                    pred_idx = np.where(self.classes_ == pred)[0]
                    if len(pred_idx) > 0:
                        vote_proba[j, pred_idx[0]] = 1.0
                all_tree_probas.append(vote_proba)
        
        # 计算所有树概率的平均值
        if len(all_tree_probas) > 0:
            avg_proba = np.mean(all_tree_probas, axis=0)
            # 确保概率归一化
            row_sums = avg_proba.sum(axis=1, keepdims=True)
            row_sums[row_sums == 0] = 1.0  # 避免除零
            avg_proba = avg_proba / row_sums
            return avg_proba
        else:
            # 如果没有树，返回均匀分布
            return np.ones((n_samples, n_classes)) / n_classes

class CustomNaiveBayes(BaseAlgorithm):
    """手写朴素贝叶斯算法"""
    
    def __init__(self, **hyperparams):
        super().__init__(**hyperparams)
        self.class_priors = None
        self.feature_stats = None
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomNaiveBayes':
        """训练朴素贝叶斯模型"""
        X = np.array(X)
        y = np.array(y)
        
        # 保存类别信息（用于predict_proba和ROC曲线）
        self.classes_ = np.unique(y)
        
        unique_classes = np.unique(y)
        n_classes = len(unique_classes)
        n_features = X.shape[1]
        
        # 计算先验概率
        self.class_priors = {}
        for cls in unique_classes:
            self.class_priors[cls] = np.sum(y == cls) / len(y)
            
        # 计算每个特征在每个类别下的均值和方差
        self.feature_stats = {}
        for cls in unique_classes:
            cls_mask = y == cls
            cls_X = X[cls_mask]
            
            # 关键修复：确保方差足够大，避免过拟合
            variance = np.var(cls_X, axis=0)
            # 如果某个特征的方差为0或非常小，设置最小方差阈值
            min_var = max(1e-3, np.mean(variance) * 0.01)  # 至少是平均方差的1%
            variance = np.maximum(variance, min_var)
            
            self.feature_stats[cls] = {
                'mean': np.mean(cls_X, axis=0),
                'var': variance  # 使用调整后的方差
            }
            
        self.is_fitted = True
        return self
        
    def _gaussian_probability(self, x: float, mean: float, var: float) -> float:
        """计算高斯概率密度"""
        return (1 / np.sqrt(2 * np.pi * var)) * np.exp(-0.5 * ((x - mean) ** 2) / var)
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = []
        
        for x in X:
            class_probabilities = {}
            
            for cls in self.class_priors.keys():
                # 计算后验概率（使用对数空间避免数值下溢）
                prior = self.class_priors[cls]
                log_likelihood = 0.0
                
                for i, feature_value in enumerate(x):
                    mean = self.feature_stats[cls]['mean'][i]
                    var = self.feature_stats[cls]['var'][i]
                    # 使用对数概率避免数值下溢
                    log_prob = np.log(self._gaussian_probability(feature_value, mean, var) + 1e-10)
                    log_likelihood += log_prob
                    
                # 使用对数空间计算，避免数值下溢
                class_probabilities[cls] = np.log(prior + 1e-10) + log_likelihood
                
            # 选择对数概率最大的类别（因为我们在对数空间计算）
            prediction = max(class_probabilities, key=class_probabilities.get)
            predictions.append(prediction)
            
        return np.array(predictions)

class CustomGradientBoosting(BaseAlgorithm):
    """手写梯度提升算法"""
    
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1, **hyperparams):
        super().__init__(**hyperparams)
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.trees = []
        self.initial_prediction = None
        
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'CustomGradientBoosting':
        """训练梯度提升模型"""
        X = np.array(X)
        y = np.array(y)
        
        # 初始化预测为均值
        self.initial_prediction = np.mean(y)
        current_predictions = np.full(len(y), self.initial_prediction)
        
        self.trees = []
        
        for i in range(self.n_estimators):
            # 计算残差（负梯度）
            residuals = y - current_predictions
            
            # 训练决策树来拟合残差
            tree = CustomDecisionTree(max_depth=3)
            tree.fit(X, residuals)
            
            # 预测残差
            tree_predictions = tree.predict(X)
            
            # 更新当前预测
            current_predictions += self.learning_rate * tree_predictions
            
            self.trees.append(tree)
            
        self.is_fitted = True
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = np.full(X.shape[0], self.initial_prediction)
        
        for tree in self.trees:
            tree_predictions = tree.predict(X)
            predictions += self.learning_rate * tree_predictions
            
        return predictions.astype(int)

# ==================== 无监督学习算法 ====================

class CustomKMeans(BaseAlgorithm):
    """手写K-Means聚类算法"""
    
    def __init__(self, n_clusters: int = 3, max_iter: int = 300, **hyperparams):
        super().__init__(**hyperparams)
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.centroids = None
        self.labels = None
        
    def _initialize_centroids(self, X: np.ndarray) -> np.ndarray:
        """初始化聚类中心"""
        n_samples, n_features = X.shape
        centroids = np.zeros((self.n_clusters, n_features))
        
        # 随机选择初始中心
        random_indices = np.random.choice(n_samples, self.n_clusters, replace=False)
        centroids = X[random_indices]
        
        return centroids
        
    def _assign_clusters(self, X: np.ndarray, centroids: np.ndarray) -> np.ndarray:
        """分配样本到最近的聚类中心"""
        distances = np.sqrt(((X - centroids[:, np.newaxis])**2).sum(axis=2))
        return np.argmin(distances, axis=0)
        
    def _update_centroids(self, X: np.ndarray, labels: np.ndarray) -> np.ndarray:
        """更新聚类中心"""
        centroids = np.zeros((self.n_clusters, X.shape[1]))
        
        for k in range(self.n_clusters):
            cluster_points = X[labels == k]
            if len(cluster_points) > 0:
                centroids[k] = np.mean(cluster_points, axis=0)
                
        return centroids
        
    def fit(self, X: np.ndarray, y: np.ndarray = None) -> 'CustomKMeans':
        """训练K-Means模型"""
        X = np.array(X)
        
        # 初始化聚类中心
        self.centroids = self._initialize_centroids(X)
        
        for iteration in range(self.max_iter):
            # 分配样本到聚类
            labels = self._assign_clusters(X, self.centroids)
            
            # 更新聚类中心
            new_centroids = self._update_centroids(X, labels)
            
            # 检查收敛
            if np.allclose(self.centroids, new_centroids):
                break
                
            self.centroids = new_centroids
            
        self.labels = self._assign_clusters(X, self.centroids)
        self.is_fitted = True
        return self
    
    def fit_with_history(self, X: np.ndarray, y: np.ndarray = None, epochs: int = 100) -> Dict[str, Any]:
        """训练K-Means模型并返回训练历史"""
        X = np.array(X)
        
        # 初始化聚类中心
        self.centroids = self._initialize_centroids(X)
        
        # 记录训练历史
        train_losses = []
        train_accuracies = []
        train_f1_scores = []
        train_precisions = []
        train_recalls = []
        
        for iteration in range(min(epochs, self.max_iter)):
            # 分配样本到聚类
            labels = self._assign_clusters(X, self.centroids)
            
            # 计算损失（簇内平方和）
            loss = 0
            for k in range(self.n_clusters):
                cluster_points = X[labels == k]
                if len(cluster_points) > 0:
                    loss += np.sum((cluster_points - self.centroids[k])**2)
            train_losses.append(float(loss))
            
            # 计算准确率（基于簇内紧密度）
            if len(set(labels)) > 1:
                from sklearn.metrics import silhouette_score
                try:
                    accuracy = silhouette_score(X, labels)
                except:
                    accuracy = 0.5  # 默认值
            else:
                accuracy = 0.5
            train_accuracies.append(float(accuracy))
            
            # 对于聚类，F1、Precision、Recall不太适用，使用默认值
            train_f1_scores.append(0.5)
            train_precisions.append(0.5)
            train_recalls.append(0.5)
            
            # 更新聚类中心
            new_centroids = self._update_centroids(X, labels)
            
            # 检查收敛
            if np.allclose(self.centroids, new_centroids):
                break
                
            self.centroids = new_centroids
            
        self.labels = self._assign_clusters(X, self.centroids)
        self.is_fitted = True
        
        return {
            'epochs': len(train_losses),
            'train_loss': train_losses,
            'val_loss': [],
            'train_accuracy': train_accuracies,
            'val_accuracy': [],
            'train_f1': train_f1_scores,
            'train_precision': train_precisions,
            'train_recall': train_recalls
        }
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测（分配到最近的聚类中心）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        return self._assign_clusters(X, self.centroids)
        
    def get_visualization_data(self, X: np.ndarray, y: np.ndarray = None) -> Dict[str, Any]:
        """获取K-Means可视化数据"""
        if not self.is_fitted:
            return {}
            
        return {
            'scatter': {
                'points': [
                    {
                        'x': float(X[i, 0]) if X.shape[1] > 0 else 0,
                        'y': float(X[i, 1]) if X.shape[1] > 1 else 0,
                        'cluster': int(self.labels[i])
                    }
                    for i in range(len(X))
                ],
                'centroids': [
                    {
                        'x': float(self.centroids[i, 0]) if self.centroids.shape[1] > 0 else 0,
                        'y': float(self.centroids[i, 1]) if self.centroids.shape[1] > 1 else 0,
                        'cluster': i
                    }
                    for i in range(len(self.centroids))
                ]
            }
        }

class CustomPCA(BaseAlgorithm):
    """手写主成分分析算法"""
    
    def __init__(self, n_components: int = 2, **hyperparams):
        super().__init__(**hyperparams)
        self.n_components = n_components
        self.components = None
        self.mean = None
        self.explained_variance_ratio = None
        
    def fit(self, X: np.ndarray, y: np.ndarray = None) -> 'CustomPCA':
        """训练PCA模型"""
        X = np.array(X)
        
        # 中心化数据
        self.mean = np.mean(X, axis=0)
        X_centered = X - self.mean
        
        # 计算协方差矩阵
        cov_matrix = np.cov(X_centered.T)
        
        # 特征值分解
        eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)
        
        # 按特征值降序排列
        idx = np.argsort(eigenvalues)[::-1]
        eigenvalues = eigenvalues[idx]
        eigenvectors = eigenvectors[:, idx]
        
        # 选择前n_components个主成分
        self.components = eigenvectors[:, :self.n_components]
        
        # 计算解释方差比
        total_variance = np.sum(eigenvalues)
        self.explained_variance_ratio = eigenvalues[:self.n_components] / total_variance
        
        self.is_fitted = True
        return self
        
    def transform(self, X: np.ndarray) -> np.ndarray:
        """降维变换"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        X_centered = X - self.mean
        return X_centered @ self.components
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测（返回降维后的数据）"""
        return self.transform(X)
        
    def get_visualization_data(self, X: np.ndarray, y: np.ndarray = None) -> Dict[str, Any]:
        """获取PCA可视化数据"""
        if not self.is_fitted:
            return {}
            
        X_transformed = self.transform(X)
        
        return {
            'scatter': {
                'points': [
                    {
                        'x': float(X_transformed[i, 0]) if X_transformed.shape[1] > 0 else 0,
                        'y': float(X_transformed[i, 1]) if X_transformed.shape[1] > 1 else 0,
                        'label': int(y[i]) if y is not None else 0
                    }
                    for i in range(len(X_transformed))
                ]
            },
            'explained_variance': {
                'ratios': [float(ratio) for ratio in self.explained_variance_ratio],
                'cumulative': [float(np.sum(self.explained_variance_ratio[:i+1])) 
                              for i in range(len(self.explained_variance_ratio))]
            }
        }

# ==================== 强化学习算法 ====================

class CustomQLearning(BaseAlgorithm):
    """手写Q-Learning算法"""
    
    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.9, 
                 epsilon: float = 0.1, **hyperparams):
        super().__init__(**hyperparams)
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.q_table = {}
        self.rewards_history = []
        
    def _discretize_state(self, state: np.ndarray) -> str:
        """将连续状态离散化"""
        # 简化的状态离散化：将每个特征四舍五入到整数
        discrete_state = tuple(np.round(state).astype(int))
        return str(discrete_state)
        
    def _choose_action(self, state: str, num_actions: int) -> int:
        """选择动作（epsilon-greedy策略）"""
        if np.random.random() < self.epsilon:
            return np.random.randint(num_actions)
        else:
            if state not in self.q_table:
                self.q_table[state] = np.zeros(num_actions)
            return np.argmax(self.q_table[state])
            
    def fit(self, X: np.ndarray, y: np.ndarray = None) -> 'CustomQLearning':
        """训练Q-Learning模型"""
        X = np.array(X)
        
        # 简化的Q-Learning实现
        num_states = min(100, X.shape[0])  # 限制状态数量
        num_actions = 4  # 假设4个动作
        
        episode_rewards = []
        
        for episode in range(50):  # 50个回合
            total_reward = 0
            
            for step in range(min(30, num_states)):  # 每回合最多30步
                state_idx = step % num_states
                state = self._discretize_state(X[state_idx])
                
                # 选择动作
                action = self._choose_action(state, num_actions)
                
                # 模拟奖励（实际应用中这里应该是环境反馈）
                reward = np.random.normal(0, 1)
                total_reward += reward
                
                # 更新Q表
                if state not in self.q_table:
                    self.q_table[state] = np.zeros(num_actions)
                    
                # 计算下一个状态
                next_state_idx = (state_idx + 1) % num_states
                next_state = self._discretize_state(X[next_state_idx])
                
                if next_state not in self.q_table:
                    self.q_table[next_state] = np.zeros(num_actions)
                    
                # Q-Learning更新规则
                current_q = self.q_table[state][action]
                max_next_q = np.max(self.q_table[next_state])
                
                self.q_table[state][action] = current_q + self.learning_rate * (
                    reward + self.discount_factor * max_next_q - current_q
                )
                
            episode_rewards.append(total_reward)
            
        self.rewards_history = episode_rewards
        self.is_fitted = True
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        """预测（返回最优动作）"""
        if not self.is_fitted:
            raise ValueError("模型尚未训练")
            
        X = np.array(X)
        predictions = []
        
        for x in X:
            state = self._discretize_state(x)
            if state in self.q_table:
                predictions.append(np.argmax(self.q_table[state]))
            else:
                predictions.append(0)  # 默认动作
                
        return np.array(predictions)
        
    def get_visualization_data(self, X: np.ndarray, y: np.ndarray = None) -> Dict[str, Any]:
        """获取Q-Learning可视化数据"""
        if not self.is_fitted:
            return {}
            
        return {
            'rewards_curve': {
                'episodes': list(range(len(self.rewards_history))),
                'rewards': [float(r) for r in self.rewards_history]
            },
            'q_values': [
                {
                    'state': state,
                    'max_q_value': float(np.max(q_values)),
                    'action_count': len(q_values)
                }
                for state, q_values in list(self.q_table.items())[:20]  # 限制显示前20个状态
            ]
        }

# ==================== 算法工厂 ====================

class AlgorithmFactory:
    """算法工厂类"""
    
    @staticmethod
    def create_algorithm(algorithm_name: str, **hyperparams) -> BaseAlgorithm:
        """创建算法实例"""
        algorithms = {
            # 监督学习
            'linear_regression': CustomLinearRegression,
            'svm': CustomSVM,
            'knn': CustomKNN,
            'logistic_regression': CustomLogisticRegression,
            'decision_tree': CustomDecisionTree,
            'random_forest': CustomRandomForest,
            'naive_bayes': CustomNaiveBayes,
            'gradient_boosting': CustomGradientBoosting,
            
            # 无监督学习
            'kmeans': CustomKMeans,
            'pca': CustomPCA,
            
            # 强化学习
            'q_learning': CustomQLearning,
        }
        
        if algorithm_name not in algorithms:
            raise ValueError(f"不支持的算法: {algorithm_name}")
        
        # 验证和转换参数
        validated_params = AlgorithmFactory._validate_hyperparams(algorithm_name, hyperparams)
            
        return algorithms[algorithm_name](**validated_params)
    
    @staticmethod
    def _validate_hyperparams(algorithm_name: str, hyperparams: dict) -> dict:
        """验证和转换超参数"""
        # 获取算法信息
        alg_info = AlgorithmFactory.get_algorithm_info()
        algorithm_config = None
        
        # 查找算法配置
        for category, subcategories in alg_info.items():
            for subcategory, algorithms in subcategories.items():
                for alg in algorithms:
                    if alg['id'] == algorithm_name:
                        algorithm_config = alg
                        break
                if algorithm_config:
                    break
            if algorithm_config:
                break
        
        if not algorithm_config:
            return hyperparams
        
        validated_params = {}
        param_configs = algorithm_config.get('hyperparams', {})
        
        for param_name, param_value in hyperparams.items():
            if param_name in param_configs:
                param_config = param_configs[param_name]
                validated_params[param_name] = AlgorithmFactory._convert_parameter(
                    param_name, param_value, param_config
                )
            else:
                # 如果参数不在配置中，直接使用原值
                validated_params[param_name] = param_value
        
        return validated_params
    
    @staticmethod
    def _convert_parameter(param_name: str, param_value: any, param_config: dict) -> any:
        """转换参数类型和验证范围"""
        param_type = param_config.get('type', 'str')
        min_val = param_config.get('min')
        max_val = param_config.get('max')
        
        try:
            # 类型转换
            if param_type == 'int':
                converted_value = int(param_value)
            elif param_type == 'float':
                converted_value = float(param_value)
            elif param_type == 'boolean':
                if isinstance(param_value, str):
                    converted_value = param_value.lower() in ['true', '1', 'yes', 'on']
                else:
                    converted_value = bool(param_value)
            elif param_type == 'select':
                # 对于选择类型，验证值是否在选项中
                options = param_config.get('options', [])
                if isinstance(options, list) and len(options) > 0:
                    if isinstance(options[0], dict):
                        # 格式: [{"value": "linear", "label": "线性核"}]
                        valid_values = [opt['value'] for opt in options]
                    else:
                        # 格式: ["linear", "rbf"]
                        valid_values = options
                    
                    if param_value not in valid_values:
                        logger.warning(f"参数 {param_name} 的值 {param_value} 不在有效选项中，使用默认值")
                        return param_config.get('default')
                converted_value = param_value
            else:
                converted_value = param_value
            
            # 范围验证
            if min_val is not None and converted_value < min_val:
                logger.warning(f"参数 {param_name} 的值 {converted_value} 小于最小值 {min_val}，调整为 {min_val}")
                converted_value = min_val
            elif max_val is not None and converted_value > max_val:
                logger.warning(f"参数 {param_name} 的值 {converted_value} 大于最大值 {max_val}，调整为 {max_val}")
                converted_value = max_val
            
            return converted_value
            
        except (ValueError, TypeError) as e:
            logger.warning(f"参数 {param_name} 转换失败: {e}，使用默认值")
            return param_config.get('default')
        
    @staticmethod
    def get_algorithm_info() -> Dict[str, Any]:
        """获取算法信息"""
        return {
            "supervised_learning": {
                "classification": [
                    {
                        "id": "logistic_regression",
                        "name": "逻辑回归",
                        "description": "手写逻辑回归算法，使用梯度下降训练",
                        "hyperparams": {
                            "epochs": {
                                "type": "int", 
                                "default": 100, 
                                "min": 10, 
                                "max": 1000,
                                "step": 10,
                                "description": "训练轮数",
                                "help": "控制训练的轮数，值越大训练时间越长但可能效果更好"
                            },
                            "learning_rate": {
                                "type": "float", 
                                "default": 0.01, 
                                "min": 0.001, 
                                "max": 0.1,
                                "step": 0.001,
                                "description": "学习率",
                                "help": "控制每次参数更新的步长，值越大收敛越快但可能不稳定"
                            }
                        }
                    },
                    {
                        "id": "svm",
                        "name": "支持向量机",
                        "description": "手写SVM算法，使用感知机实现",
                        "hyperparams": {
                            "epochs": {
                                "type": "int", 
                                "default": 100, 
                                "min": 10, 
                                "max": 1000,
                                "step": 10,
                                "description": "训练轮数",
                                "help": "控制训练的轮数，值越大训练时间越长但可能效果更好"
                            },
                            "C": {
                                "type": "float", 
                                "default": 1.0, 
                                "min": 0.01, 
                                "max": 100.0,
                                "step": 0.1,
                                "description": "正则化参数",
                                "help": "控制模型复杂度，值越大对误分类惩罚越重"
                            },
                            "kernel": {
                                "type": "select", 
                                "default": "linear", 
                                "options": [
                                    {"value": "linear", "label": "线性核"},
                                    {"value": "rbf", "label": "径向基核"}
                                ],
                                "description": "核函数类型",
                                "help": "选择不同的核函数来映射数据到高维空间"
                            }
                        }
                    },
                    {
                        "id": "knn",
                        "name": "K近邻",
                        "description": "手写KNN算法，使用欧几里得距离",
                        "hyperparams": {
                            "n_neighbors": {
                                "type": "int", 
                                "default": 5, 
                                "min": 1, 
                                "max": 50,
                                "step": 1,
                                "description": "邻居数量",
                                "help": "用于预测的最近邻居数量，值越小模型越复杂"
                            }
                        }
                    },
                    {
                        "id": "decision_tree",
                        "name": "决策树",
                        "description": "手写决策树算法，使用基尼不纯度",
                        "hyperparams": {
                            "max_depth": {
                                "type": "int", 
                                "default": 10, 
                                "min": 1, 
                                "max": 50,
                                "step": 1,
                                "description": "最大深度",
                                "help": "树的最大深度，值越小模型越简单，防止过拟合"
                            },
                            "min_samples_split": {
                                "type": "int", 
                                "default": 2, 
                                "min": 2, 
                                "max": 100,
                                "step": 1,
                                "description": "最小分割样本数",
                                "help": "内部节点分割所需的最小样本数，值越大模型越简单"
                            }
                        }
                    },
                    {
                        "id": "random_forest",
                        "name": "随机森林",
                        "description": "手写随机森林算法，集成多个决策树",
                        "hyperparams": {
                            "n_estimators": {
                                "type": "int", 
                                "default": 100, 
                                "min": 10, 
                                "max": 1000,
                                "step": 10,
                                "description": "树的数量",
                                "help": "随机森林中决策树的数量，值越大模型越稳定但训练时间越长"
                            },
                            "max_depth": {
                                "type": "int", 
                                "default": 10, 
                                "min": 1, 
                                "max": 50,
                                "step": 1,
                                "description": "最大深度",
                                "help": "每棵树的最大深度，值越小模型越简单，防止过拟合"
                            },
                            "min_samples_split": {
                                "type": "int", 
                                "default": 2, 
                                "min": 2, 
                                "max": 100,
                                "step": 1,
                                "description": "最小分割样本数",
                                "help": "每棵树内部节点分割所需的最小样本数"
                            }
                        }
                    },
                    {
                        "id": "naive_bayes",
                        "name": "朴素贝叶斯",
                        "description": "手写朴素贝叶斯算法，使用高斯分布",
                        "hyperparams": {
                        }
                    },
                    {
                        "id": "gradient_boosting",
                        "name": "梯度提升",
                        "description": "手写梯度提升算法，使用决策树作为弱学习器",
                        "hyperparams": {
                            "n_estimators": {
                                "type": "int", 
                                "default": 100, 
                                "min": 10, 
                                "max": 1000,
                                "step": 10,
                                "description": "提升器数量",
                                "help": "梯度提升中弱学习器的数量，值越大模型越复杂但可能过拟合"
                            },
                            "learning_rate": {
                                "type": "float", 
                                "default": 0.1, 
                                "min": 0.01, 
                                "max": 1.0,
                                "step": 0.01,
                                "description": "学习率",
                                "help": "每个弱学习器的贡献权重，值越小需要更多提升器但更稳定"
                            },
                            "max_depth": {
                                "type": "int", 
                                "default": 3, 
                                "min": 1, 
                                "max": 10,
                                "step": 1,
                                "description": "弱学习器深度",
                                "help": "每个弱学习器（决策树）的最大深度，值越小模型越简单"
                            }
                        }
                    }
                ],
                "regression": [
                    {
                        "id": "linear_regression",
                        "name": "线性回归",
                        "description": "手写线性回归算法，使用最小二乘法",
                        "hyperparams": {
                            "fit_intercept": {
                                "type": "bool",
                                "default": True,
                                "description": "是否拟合截距",
                                "help": "是否计算截距项，False表示强制通过原点"
                            }
                        }
                    }
                ]
            },
            "unsupervised_learning": {
                "clustering": [
                    {
                        "id": "kmeans",
                        "name": "K-Means聚类",
                        "description": "手写K-Means算法，使用欧几里得距离",
                        "hyperparams": {
                            "n_clusters": {
                                "type": "int", 
                                "default": 3, 
                                "min": 2, 
                                "max": 20,
                                "step": 1,
                                "description": "聚类数量",
                                "help": "要发现的聚类中心数量，需要根据数据特点选择"
                            },
                            "max_iter": {
                                "type": "int", 
                                "default": 300, 
                                "min": 10, 
                                "max": 1000,
                                "step": 10,
                                "description": "最大迭代次数",
                                "help": "K-Means算法的最大迭代次数，值越大收敛越好但时间越长"
                            },
                            "n_init": {
                                "type": "int", 
                                "default": 10, 
                                "min": 1, 
                                "max": 100,
                                "step": 1,
                                "description": "初始化次数",
                                "help": "使用不同初始中心运行算法的次数，选择最佳结果"
                            }
                        }
                    }
                ],
                "dimensionality_reduction": [
                    {
                        "id": "pca",
                        "name": "主成分分析",
                        "description": "手写PCA算法，使用特征值分解",
                        "hyperparams": {
                            "n_components": {
                                "type": "int", 
                                "default": 2, 
                                "min": 1, 
                                "max": 10,
                                "step": 1,
                                "description": "主成分数量",
                                "help": "降维后的特征数量，通常选择能解释大部分方差的数量"
                            }
                        }
                    }
                ]
            },
            "reinforcement_learning": {
                "rl_algorithms": [
                    {
                        "id": "q_learning",
                        "name": "Q-Learning",
                        "description": "手写Q-Learning算法，使用epsilon-greedy策略",
                        "hyperparams": {
                            "learning_rate": {
                                "type": "float", 
                                "default": 0.1, 
                                "min": 0.01, 
                                "max": 1.0,
                                "step": 0.01,
                                "description": "学习率",
                                "help": "Q值更新的学习率，值越大学习越快但可能不稳定"
                            },
                            "discount_factor": {
                                "type": "float", 
                                "default": 0.9, 
                                "min": 0.1, 
                                "max": 1.0,
                                "step": 0.1,
                                "description": "折扣因子",
                                "help": "对未来奖励的折扣程度，值越大越重视长期奖励"
                            },
                            "epsilon": {
                                "type": "float", 
                                "default": 0.1, 
                                "min": 0.01, 
                                "max": 1.0,
                                "step": 0.01,
                                "description": "探索率",
                                "help": "随机探索的概率，值越大探索越多但可能影响收敛"
                            }
                        }
                    }
                ]
            }
        }

# ==================== 测试和示例 ====================

def test_algorithms():
    """测试所有算法"""
    from sklearn.datasets import make_classification, make_regression, make_blobs
    from sklearn.model_selection import train_test_split
    
    print("🧪 测试手写机器学习算法")
    print("=" * 50)
    
    # 测试分类算法
    print("\n📊 测试分类算法...")
    X_class, y_class = make_classification(n_samples=100, n_features=4, n_classes=2, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X_class, y_class, test_size=0.2, random_state=42)
    
    classification_algorithms = ['logistic_regression', 'svm', 'knn', 'decision_tree', 'random_forest', 'naive_bayes']
    
    for alg_name in classification_algorithms:
        try:
            model = AlgorithmFactory.create_algorithm(alg_name)
            model.fit(X_train, y_train)
            predictions = model.predict(X_test)
            accuracy = np.mean(predictions == y_test)
            print(f"  {alg_name}: 准确率 = {accuracy:.3f}")
        except Exception as e:
            print(f"  {alg_name}: 错误 - {e}")
    
    # 测试回归算法
    print("\n📈 测试回归算法...")
    X_reg, y_reg = make_regression(n_samples=100, n_features=4, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X_reg, y_reg, test_size=0.2, random_state=42)
    
    try:
        model = AlgorithmFactory.create_algorithm('linear_regression')
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        mse = np.mean((predictions - y_test) ** 2)
        print(f"  linear_regression: MSE = {mse:.3f}")
    except Exception as e:
        print(f"  linear_regression: 错误 - {e}")
    
    # 测试聚类算法
    print("\n🎯 测试聚类算法...")
    X_cluster, y_cluster = make_blobs(n_samples=100, centers=3, random_state=42)
    
    try:
        model = AlgorithmFactory.create_algorithm('kmeans', n_clusters=3)
        model.fit(X_cluster)
        predictions = model.predict(X_cluster)
        print(f"  kmeans: 聚类完成，发现 {len(np.unique(predictions))} 个聚类")
    except Exception as e:
        print(f"  kmeans: 错误 - {e}")
    
    # 测试降维算法
    print("\n📉 测试降维算法...")
    try:
        model = AlgorithmFactory.create_algorithm('pca', n_components=2)
        model.fit(X_class)
        X_transformed = model.transform(X_class)
        print(f"  pca: 降维完成，形状从 {X_class.shape} 到 {X_transformed.shape}")
    except Exception as e:
        print(f"  pca: 错误 - {e}")
    
    # 测试强化学习算法
    print("\n🤖 测试强化学习算法...")
    try:
        model = AlgorithmFactory.create_algorithm('q_learning')
        model.fit(X_class)
        predictions = model.predict(X_class[:10])
        print(f"  q_learning: 训练完成，预测了 {len(predictions)} 个动作")
    except Exception as e:
        print(f"  q_learning: 错误 - {e}")
    
    print("\n✅ 所有算法测试完成！")

if __name__ == "__main__":
    test_algorithms()
