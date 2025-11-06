#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动适应性机器学习脚本
能够根据数据集特征自动选择最适合的算法，并可视化损失
支持十大经典机器学习算法
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, mean_squared_error, r2_score
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.cluster import KMeans
from sklearn.naive_bayes import GaussianNB
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class AutoML:
    """自动机器学习类"""
    
    def __init__(self):
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = None
        self.label_encoder = None
        self.task_type = None
        self.best_model = None
        self.best_score = 0
        self.results = {}
        
    def load_data(self, file_path):
        """加载数据"""
        print(f"正在加载数据: {file_path}")
        try:
            self.data = pd.read_csv(file_path)
            print(f"数据加载成功，形状: {self.data.shape}")
            return True
        except Exception as e:
            print(f"数据加载失败: {e}")
            return False
    
    def analyze_data(self):
        """分析数据特征"""
        print("\n=== 数据特征分析 ===")
        
        # 基本信息
        print(f"数据集形状: {self.data.shape}")
        print(f"特征数量: {self.data.shape[1] - 1}")
        print(f"样本数量: {self.data.shape[0]}")
        
        # 数据类型
        print("\n数据类型:")
        print(self.data.dtypes)
        
        # 缺失值
        missing_values = self.data.isnull().sum()
        if missing_values.sum() > 0:
            print("\n缺失值:")
            print(missing_values[missing_values > 0])
        else:
            print("\n无缺失值")
        
        # 目标变量分析
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        
        print(f"\n数值特征: {len(numeric_cols)} 个")
        print(f"分类特征: {len(categorical_cols)} 个")
        
        # 确定任务类型
        self._determine_task_type(numeric_cols, categorical_cols)
        
        return numeric_cols, categorical_cols
    
    def _determine_task_type(self, numeric_cols, categorical_cols):
        """确定任务类型"""
        # 检查是否有文本数据
        text_features = []
        for col in categorical_cols:
            if self.data[col].dtype == 'object':
                # 检查是否包含文本内容
                sample_values = self.data[col].dropna().astype(str)
                if any(len(str(val)) > 50 for val in sample_values.head(10)):
                    text_features.append(col)
        
        if text_features:
            self.task_type = 'text_classification'
            print(f"\n检测到文本分类任务，文本特征: {text_features}")
            return
        
        # 检查目标变量
        target_candidates = []
        
        # 如果是分类数据，选择最后一列作为目标
        if len(categorical_cols) > 0:
            target_candidates.append(categorical_cols[-1])
        
        # 如果是数值数据，检查是否有明显的目标变量
        if len(numeric_cols) > 0:
            # 检查数值列的分布，选择最可能是目标的列
            for col in numeric_cols:
                unique_ratio = self.data[col].nunique() / len(self.data)
                if 0.01 < unique_ratio < 0.5:  # 适中的唯一值比例
                    target_candidates.append(col)
        
        if not target_candidates:
            # 如果没有明确的目标变量，使用聚类
            self.task_type = 'clustering'
            print("\n检测到聚类任务")
        else:
            target = target_candidates[0]
            unique_ratio = self.data[target].nunique() / len(self.data)
            
            if unique_ratio < 0.05:  # 分类任务
                self.task_type = 'classification'
                print(f"\n检测到分类任务，目标变量: {target}")
            else:  # 回归任务
                self.task_type = 'regression'
                print(f"\n检测到回归任务，目标变量: {target}")
    
    def preprocess_data(self):
        """数据预处理"""
        print(f"\n=== 数据预处理 ({self.task_type}) ===")
        
        if self.task_type == 'text_classification':
            self._preprocess_text_data()
        elif self.task_type == 'clustering':
            self._preprocess_clustering_data()
        else:
            self._preprocess_standard_data()
    
    def _preprocess_text_data(self):
        """文本数据预处理"""
        # 找到文本列和目标列
        text_col = None
        target_col = None
        
        for col in self.data.columns:
            if self.data[col].dtype == 'object':
                sample_values = self.data[col].dropna().astype(str)
                if any(len(str(val)) > 50 for val in sample_values.head(10)):
                    text_col = col
                else:
                    target_col = col
        
        if not text_col or not target_col:
            print("无法识别文本特征和目标变量")
            return
        
        # 文本向量化
        print(f"文本向量化: {text_col}")
        vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        X = vectorizer.fit_transform(self.data[text_col].fillna(''))
        X = X.toarray()
        
        # 目标变量编码
        self.label_encoder = LabelEncoder()
        y = self.label_encoder.fit_transform(self.data[target_col].fillna('Unknown'))
        
        # 划分数据集
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"训练集: {self.X_train.shape}, 测试集: {self.X_test.shape}")
    
    def _preprocess_clustering_data(self):
        """聚类数据预处理"""
        # 选择数值特征
        numeric_data = self.data.select_dtypes(include=[np.number])
        
        if numeric_data.empty:
            print("没有找到数值特征用于聚类")
            return
        
        # 标准化
        self.scaler = StandardScaler()
        X = self.scaler.fit_transform(numeric_data.fillna(numeric_data.mean()))
        
        self.X_train = X
        self.X_test = X  # 聚类不需要测试集
        
        print(f"聚类数据形状: {X.shape}")
    
    def _preprocess_standard_data(self):
        """标准数据预处理"""
        # 分离特征和目标
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            print("没有找到数值特征")
            return
        
        # 确定目标变量
        target_col = None
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        
        if self.task_type == 'classification' and len(categorical_cols) > 0:
            target_col = categorical_cols[-1]
        elif self.task_type == 'regression' and len(numeric_cols) > 0:
            # 选择最后一个数值列作为目标
            target_col = numeric_cols[-1]
        
        if not target_col:
            print("无法确定目标变量")
            return
        
        # 特征和目标
        feature_cols = [col for col in numeric_cols if col != target_col]
        X = self.data[feature_cols].fillna(self.data[feature_cols].mean())
        y = self.data[target_col]
        
        # 处理目标变量
        if self.task_type == 'classification':
            self.label_encoder = LabelEncoder()
            y = self.label_encoder.fit_transform(y.fillna('Unknown'))
        
        # 标准化特征
        self.scaler = StandardScaler()
        X = self.scaler.fit_transform(X)
        
        # 划分数据集
        if self.task_type == 'classification':
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
        else:
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
        
        print(f"特征: {len(feature_cols)} 个")
        print(f"训练集: {self.X_train.shape}, 测试集: {self.X_test.shape}")
    
    def select_best_algorithm(self):
        """选择最佳算法"""
        print(f"\n=== 算法选择 ({self.task_type}) ===")
        
        algorithms = self._get_algorithms()
        best_score = -np.inf
        best_model = None
        
        for name, model in algorithms.items():
            try:
                print(f"\n测试算法: {name}")
                score = self._evaluate_model(model)
                self.results[name] = score
                
                if score > best_score:
                    best_score = score
                    best_model = model
                    
                print(f"得分: {score:.4f}")
                
            except Exception as e:
                print(f"算法 {name} 执行失败: {e}")
                self.results[name] = -np.inf
        
        self.best_model = best_model
        self.best_score = best_score
        
        print(f"\n最佳算法: {list(algorithms.keys())[list(self.results.values()).index(best_score)]}")
        print(f"最佳得分: {best_score:.4f}")
    
    def _get_algorithms(self):
        """获取适合的算法列表"""
        algorithms = {}
        
        if self.task_type == 'classification':
            algorithms = {
                '逻辑回归': LogisticRegression(random_state=42, max_iter=1000),
                '支持向量机': SVC(random_state=42),
                'K近邻': KNeighborsClassifier(n_neighbors=5),
                '决策树': DecisionTreeClassifier(random_state=42),
                '随机森林': RandomForestClassifier(random_state=42, n_estimators=100),
                '朴素贝叶斯': GaussianNB(),
                '梯度提升': GradientBoostingClassifier(random_state=42)
            }
        elif self.task_type == 'regression':
            algorithms = {
                '线性回归': LinearRegression(),
                '支持向量回归': SVR(),
                'K近邻回归': KNeighborsRegressor(n_neighbors=5),
                '决策树回归': DecisionTreeRegressor(random_state=42),
                '随机森林回归': RandomForestRegressor(random_state=42, n_estimators=100),
                '梯度提升回归': GradientBoostingRegressor(random_state=42)
            }
        elif self.task_type == 'clustering':
            algorithms = {
                'K-Means': KMeans(n_clusters=3, random_state=42),
                'K-Means (5类)': KMeans(n_clusters=5, random_state=42),
                'K-Means (8类)': KMeans(n_clusters=8, random_state=42)
            }
        elif self.task_type == 'text_classification':
            algorithms = {
                '朴素贝叶斯': GaussianNB(),
                '逻辑回归': LogisticRegression(random_state=42, max_iter=1000),
                '支持向量机': SVC(random_state=42),
                '随机森林': RandomForestClassifier(random_state=42, n_estimators=100)
            }
        
        return algorithms
    
    def _evaluate_model(self, model):
        """评估模型"""
        if self.task_type == 'clustering':
            # 聚类评估使用轮廓系数
            from sklearn.metrics import silhouette_score
            labels = model.fit_predict(self.X_train)
            score = silhouette_score(self.X_train, labels)
            return score
        else:
            # 分类和回归使用交叉验证
            cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=5)
            return cv_scores.mean()
    
    def train_and_visualize(self):
        """训练模型并可视化损失"""
        print(f"\n=== 训练最佳模型并可视化 ===")
        
        if not self.best_model:
            print("没有可用的最佳模型")
            return
        
        # 训练模型
        if self.task_type == 'clustering':
            self._train_clustering_model()
        else:
            self._train_standard_model()
    
    def _train_clustering_model(self):
        """训练聚类模型"""
        print("训练聚类模型...")
        
        # 训练模型
        labels = self.best_model.fit_predict(self.X_train)
        
        # 可视化聚类结果
        if self.X_train.shape[1] >= 2:
            plt.figure(figsize=(15, 5))
            
            # 原始数据
            plt.subplot(1, 3, 1)
            plt.scatter(self.X_train[:, 0], self.X_train[:, 1], alpha=0.6)
            plt.title('原始数据')
            plt.xlabel('特征 1')
            plt.ylabel('特征 2')
            
            # 聚类结果
            plt.subplot(1, 3, 2)
            scatter = plt.scatter(self.X_train[:, 0], self.X_train[:, 1], c=labels, cmap='viridis', alpha=0.6)
            plt.title('聚类结果')
            plt.xlabel('特征 1')
            plt.ylabel('特征 2')
            plt.colorbar(scatter)
            
            # 聚类中心
            plt.subplot(1, 3, 3)
            plt.scatter(self.X_train[:, 0], self.X_train[:, 1], c=labels, cmap='viridis', alpha=0.3)
            plt.scatter(self.best_model.cluster_centers_[:, 0], 
                       self.best_model.cluster_centers_[:, 1], 
                       c='red', marker='x', s=200, linewidths=3)
            plt.title('聚类中心和结果')
            plt.xlabel('特征 1')
            plt.ylabel('特征 2')
            
            plt.tight_layout()
            plt.show()
        
        # 显示聚类统计
        unique_labels, counts = np.unique(labels, return_counts=True)
        print("\n聚类统计:")
        for label, count in zip(unique_labels, counts):
            print(f"类别 {label}: {count} 个样本")
    
    def _train_standard_model(self):
        """训练标准模型"""
        print("训练模型...")
        
        # 训练模型
        self.best_model.fit(self.X_train, self.y_train)
        
        # 预测
        y_pred = self.best_model.predict(self.X_test)
        
        # 评估结果
        if self.task_type == 'classification' or self.task_type == 'text_classification':
            self._visualize_classification_results(y_pred)
        else:
            self._visualize_regression_results(y_pred)
        
        # 可视化算法性能对比
        self._visualize_algorithm_comparison()
    
    def _visualize_classification_results(self, y_pred):
        """可视化分类结果"""
        plt.figure(figsize=(15, 5))
        
        # 准确率
        accuracy = accuracy_score(self.y_test, y_pred)
        print(f"测试准确率: {accuracy:.4f}")
        
        # 混淆矩阵
        plt.subplot(1, 3, 1)
        cm = confusion_matrix(self.y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title(f'混淆矩阵\n准确率: {accuracy:.4f}')
        plt.xlabel('预测值')
        plt.ylabel('真实值')
        
        # 分类报告
        plt.subplot(1, 3, 2)
        report = classification_report(self.y_test, y_pred, output_dict=True)
        
        # 提取各类别的精确率、召回率和F1分数
        classes = list(report.keys())[:-3]  # 排除平均值
        precision = [report[cls]['precision'] for cls in classes]
        recall = [report[cls]['recall'] for cls in classes]
        f1 = [report[cls]['f1-score'] for cls in classes]
        
        x = np.arange(len(classes))
        width = 0.25
        
        plt.bar(x - width, precision, width, label='精确率', alpha=0.8)
        plt.bar(x, recall, width, label='召回率', alpha=0.8)
        plt.bar(x + width, f1, width, label='F1分数', alpha=0.8)
        
        plt.xlabel('类别')
        plt.ylabel('分数')
        plt.title('分类性能指标')
        plt.xticks(x, classes, rotation=45)
        plt.legend()
        plt.ylim(0, 1)
        
        # 预测分布
        plt.subplot(1, 3, 3)
        unique_true, counts_true = np.unique(self.y_test, return_counts=True)
        unique_pred, counts_pred = np.unique(y_pred, return_counts=True)
        
        x = np.arange(len(unique_true))
        width = 0.35
        
        plt.bar(x - width/2, counts_true, width, label='真实分布', alpha=0.8)
        plt.bar(x + width/2, counts_pred, width, label='预测分布', alpha=0.8)
        
        plt.xlabel('类别')
        plt.ylabel('样本数量')
        plt.title('预测分布对比')
        plt.xticks(x, unique_true)
        plt.legend()
        
        plt.tight_layout()
        plt.show()
    
    def _visualize_regression_results(self, y_pred):
        """可视化回归结果"""
        plt.figure(figsize=(15, 5))
        
        # 计算评估指标
        mse = mean_squared_error(self.y_test, y_pred)
        r2 = r2_score(self.y_test, y_pred)
        
        print(f"均方误差 (MSE): {mse:.4f}")
        print(f"决定系数 (R2): {r2:.4f}")
        
        # 预测 vs 真实值
        plt.subplot(1, 3, 1)
        plt.scatter(self.y_test, y_pred, alpha=0.6)
        plt.plot([self.y_test.min(), self.y_test.max()], 
                [self.y_test.min(), self.y_test.max()], 'r--', lw=2)
        plt.xlabel('真实值')
        plt.ylabel('预测值')
        plt.title(f'预测 vs 真实值\nR2 = {r2:.4f}')
        
        # 残差图
        plt.subplot(1, 3, 2)
        residuals = self.y_test - y_pred
        plt.scatter(y_pred, residuals, alpha=0.6)
        plt.axhline(y=0, color='r', linestyle='--')
        plt.xlabel('预测值')
        plt.ylabel('残差')
        plt.title('残差图')
        
        # 误差分布
        plt.subplot(1, 3, 3)
        plt.hist(residuals, bins=20, alpha=0.7, edgecolor='black')
        plt.xlabel('残差')
        plt.ylabel('频次')
        plt.title('误差分布')
        plt.axvline(x=0, color='r', linestyle='--')
        
        plt.tight_layout()
        plt.show()
    
    def _visualize_algorithm_comparison(self):
        """可视化算法性能对比"""
        if len(self.results) < 2:
            return
        
        plt.figure(figsize=(12, 6))
        
        # 提取结果
        algorithms = list(self.results.keys())
        scores = list(self.results.values())
        
        # 创建颜色映射
        colors = ['red' if score == max(scores) else 'skyblue' for score in scores]
        
        # 绘制柱状图
        bars = plt.bar(algorithms, scores, color=colors, alpha=0.7, edgecolor='black')
        
        # 添加数值标签
        for bar, score in zip(bars, scores):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                    f'{score:.4f}', ha='center', va='bottom')
        
        plt.xlabel('算法')
        plt.ylabel('交叉验证得分')
        plt.title('算法性能对比')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        
        # 突出显示最佳算法
        best_idx = scores.index(max(scores))
        bars[best_idx].set_edgecolor('red')
        bars[best_idx].set_linewidth(3)
        
        plt.tight_layout()
        plt.show()
    
    def run(self, file_path):
        """运行完整的自动机器学习流程"""
        print("=== 自动机器学习系统 ===")
        
        # 加载数据
        if not self.load_data(file_path):
            return
        
        # 分析数据
        self.analyze_data()
        
        # 预处理数据
        self.preprocess_data()
        
        # 选择最佳算法
        self.select_best_algorithm()
        
        # 训练和可视化
        self.train_and_visualize()
        
        print("\n=== 自动机器学习完成 ===")

def main():
    """主函数"""
    import sys
    
    # 创建自动机器学习实例
    auto_ml = AutoML()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # 默认使用当前目录下的数据集
        import os
        datasets = ['datasets/Iris.csv', 'datasets/poem.csv']
        
        print("可用的数据集:")
        for i, dataset in enumerate(datasets):
            if os.path.exists(dataset):
                print(f"{i+1}. {dataset}")
        
        try:
            choice = int(input("请选择数据集 (输入数字): ")) - 1
            if 0 <= choice < len(datasets) and os.path.exists(datasets[choice]):
                file_path = datasets[choice]
            else:
                print("无效选择，使用默认数据集")
                file_path = datasets[0] if os.path.exists(datasets[0]) else datasets[1]
        except:
            print("使用默认数据集")
            file_path = datasets[0] if os.path.exists(datasets[0]) else datasets[1]
    
    # 运行自动机器学习
    auto_ml.run(file_path)

if __name__ == "__main__":
    main()
