# AutoML 自动机器学习平台
## 项目简介与PPT介绍

---

## 📋 项目概述

**AutoML 自动机器学习平台** 是一个集成了手写算法实现、智能参数调优、可视化分析的全栈机器学习平台，支持监督学习、无监督学习和强化学习三大类算法。

### 🎯 核心特色
- **手写算法实现**: 10+种机器学习算法从零实现
- **智能参数调优**: 可视化超参数编辑器
- **多模态学习**: 支持分类、回归、聚类、强化学习
- **实时可视化**: 训练过程可视化与结果分析
- **用户友好**: 拖拽式界面，一键训练

---

## 🖥️ 前端模块架构

### 1. 核心组件层
```
📁 src/components/
├── 📄 DatasetSelector.vue      # 数据集选择器
├── 📄 AlgorithmList.vue        # 算法列表
├── 📄 HyperparamEditor.vue    # 超参数编辑器
├── 📄 TrainButton.vue         # 训练控制
└── 📄 VisualCanvas.vue        # 可视化画布
```

### 2. 可视化组件层
```
📁 src/components/charts/
├── 📄 ScatterChart.vue        # 散点图
├── 📄 ConfusionMatrix.vue     # 混淆矩阵
├── 📄 RegressionPlot.vue      # 回归图
├── 📄 ClusteringVisual.vue    # 聚类可视化
└── 📄 RLVisual.vue           # 强化学习可视化
```

### 3. 页面视图层
```
📁 src/views/
├── 📄 MainDashboard.vue       # 主控制台
├── 📄 MLDashboard.vue         # 机器学习面板
└── 📄 SimpleDashboard.vue     # 简化面板
```

### 4. 状态管理层
```
📁 src/stores/
└── 📄 useMLStore.js           # 全局状态管理
```

---

## 🔧 前端核心功能模块

### 📊 数据集管理模块
- **内置数据集**: Iris、Wine、Poem等经典数据集
- **文件上传**: 支持CSV格式，智能编码检测
- **数据预览**: 实时显示数据前几行
- **任务类型识别**: 自动识别分类/回归/聚类任务
- **数据预处理**: 自动清理和标准化

### 🎛️ 算法选择模块
- **分类算法**: 逻辑回归、SVM、KNN、决策树、随机森林、朴素贝叶斯
- **回归算法**: 线性回归、梯度提升
- **聚类算法**: K-Means、DBSCAN
- **强化学习**: Q-Learning、DQN
- **降维算法**: PCA主成分分析

### ⚙️ 超参数调优模块
- **可视化编辑器**: 直观的参数调节界面
- **快速预设**: 快速、精确、平衡三种模式
- **参数验证**: 实时范围检查和错误提示
- **智能描述**: 参数说明和最佳实践建议
- **实时调参**: 参数变化时自动重新训练

### 📈 可视化分析模块
- **训练过程可视化**: 实时显示训练进度
- **性能指标展示**: 准确率、精确率、召回率等
- **结果图表**: 散点图、混淆矩阵、回归图
- **聚类可视化**: 聚类结果散点图
- **强化学习曲线**: 奖励曲线、损失曲线

---

## 🚀 后端算法架构

### 1. 核心算法模块
```
📁 backend/app/
├── 📄 algorithms_custom.py    # 手写算法实现
├── 📄 algorithms.py           # 算法接口管理
├── 📄 training.py            # 训练逻辑
├── 📄 datasets.py            # 数据集管理
└── 📄 schemas.py             # 数据模型
```

### 2. 手写算法实现

#### 🎯 监督学习算法
```python
# 线性回归 - 最小二乘法实现
class LinearRegression:
    def fit(self, X, y):
        # 解析方程: (X^T * X)^-1 * X^T * y
        self.weights = np.linalg.inv(X.T @ X) @ X.T @ y
    
    def predict(self, X):
        return X @ self.weights

# 逻辑回归 - 梯度下降实现
class LogisticRegression:
    def fit(self, X, y, learning_rate=0.01, max_iter=1000):
        # 使用梯度下降优化损失函数
        for _ in range(max_iter):
            predictions = self._sigmoid(X @ self.weights)
            gradient = X.T @ (predictions - y) / len(y)
            self.weights -= learning_rate * gradient
```

#### 🌳 决策树算法
```python
class DecisionTree:
    def _calculate_entropy(self, y):
        # 计算信息熵
        unique, counts = np.unique(y, return_counts=True)
        probabilities = counts / len(y)
        return -np.sum(probabilities * np.log2(probabilities))
    
    def _find_best_split(self, X, y):
        # 寻找最佳分割点
        best_gain = 0
        best_feature = None
        best_threshold = None
        
        for feature in range(X.shape[1]):
            thresholds = np.unique(X[:, feature])
            for threshold in thresholds:
                gain = self._calculate_information_gain(X, y, feature, threshold)
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature
                    best_threshold = threshold
```

#### 🌲 随机森林算法
```python
class RandomForest:
    def fit(self, X, y, n_estimators=100, max_depth=10):
        self.trees = []
        for _ in range(n_estimators):
            # 自助采样
            bootstrap_indices = np.random.choice(len(X), size=len(X), replace=True)
            X_bootstrap = X[bootstrap_indices]
            y_bootstrap = y[bootstrap_indices]
            
            # 特征随机选择
            n_features = int(np.sqrt(X.shape[1]))
            selected_features = np.random.choice(X.shape[1], n_features, replace=False)
            
            tree = DecisionTree(max_depth=max_depth)
            tree.fit(X_bootstrap[:, selected_features], y_bootstrap)
            self.trees.append((tree, selected_features))
```

#### 🎯 聚类算法
```python
class KMeans:
    def fit(self, X, n_clusters=3, max_iter=300):
        # 随机初始化聚类中心
        self.centroids = X[np.random.choice(X.shape[0], n_clusters, replace=False)]
        
        for _ in range(max_iter):
            # 分配数据点到最近的聚类中心
            distances = np.sqrt(((X - self.centroids[:, np.newaxis])**2).sum(axis=2))
            self.labels = np.argmin(distances, axis=0)
            
            # 更新聚类中心
            new_centroids = np.array([X[self.labels == k].mean(axis=0) 
                                     for k in range(n_clusters)])
            
            if np.allclose(self.centroids, new_centroids):
                break
            self.centroids = new_centroids
```

#### 🧠 强化学习算法
```python
class QLearningAgent:
    def __init__(self, n_states, n_actions, learning_rate=0.1, discount_factor=0.9):
        self.q_table = np.zeros((n_states, n_actions))
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
    
    def choose_action(self, state, epsilon=0.1):
        if np.random.random() < epsilon:
            return np.random.choice(self.n_actions)
        return np.argmax(self.q_table[state])
    
    def update_q_table(self, state, action, reward, next_state):
        # Q-learning更新规则
        current_q = self.q_table[state, action]
        max_next_q = np.max(self.q_table[next_state])
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * max_next_q - current_q)
        self.q_table[state, action] = new_q
```

### 3. 算法工厂模式
```python
class AlgorithmFactory:
    @staticmethod
    def create_algorithm(algorithm_id, **params):
        algorithms = {
            'linear_regression': LinearRegression,
            'logistic_regression': LogisticRegression,
            'decision_tree': DecisionTree,
            'random_forest': RandomForest,
            'kmeans': KMeans,
            'q_learning': QLearningAgent
        }
        return algorithms[algorithm_id](**params)
```

---

## 🎨 技术栈与架构

### 前端技术栈
- **框架**: Vue.js 3 + Composition API
- **构建工具**: Vite
- **样式**: Tailwind CSS
- **状态管理**: Pinia
- **图表**: 自定义图表组件

### 后端技术栈
- **框架**: FastAPI
- **数据处理**: Pandas + NumPy
- **机器学习**: 手写算法实现
- **异步处理**: asyncio
- **API文档**: Swagger UI

### 系统架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端界面      │    │   后端API       │    │   算法引擎       │
│                │    │                │    │                │
│ • 数据选择      │◄──►│ • 数据集管理    │◄──►│ • 手写算法       │
│ • 算法配置      │    │ • 训练调度      │    │ • 参数优化       │
│ • 可视化展示    │    │ • 结果返回      │    │ • 模型评估       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🏆 项目亮点

### 1. 教育价值
- **从零实现**: 所有算法都是手写实现，深入理解原理
- **代码透明**: 算法实现过程完全可见
- **参数可调**: 每个参数都有详细说明和调优建议

### 2. 技术特色
- **模块化设计**: 前后端完全解耦，易于扩展
- **异步训练**: 支持长时间训练任务，不阻塞界面
- **实时反馈**: 训练过程实时可视化
- **智能识别**: 自动识别任务类型和最佳算法

### 3. 用户体验
- **拖拽式操作**: 直观的界面设计
- **一键训练**: 简化复杂的机器学习流程
- **结果可视化**: 丰富的图表和指标展示
- **参数预设**: 快速开始，无需专业知识

---

## 📊 应用场景

### 🎓 教育领域
- 机器学习课程教学
- 算法原理演示
- 学生实验平台

### 🔬 研究领域
- 算法性能对比
- 参数调优实验
- 新算法验证

### 🏢 企业应用
- 数据科学团队培训
- 快速原型验证
- 算法效果展示

---

## 🚀 未来规划

### 短期目标
- [ ] 增加更多算法实现
- [ ] 优化可视化效果
- [ ] 添加模型导出功能

### 长期目标
- [ ] 支持深度学习算法
- [ ] 集成AutoML自动调优
- [ ] 云端部署支持
- [ ] 多用户协作功能

---

## 📈 项目成果

### 技术指标
- **算法数量**: 10+ 种手写实现
- **代码行数**: 5000+ 行
- **模块数量**: 20+ 个组件
- **API接口**: 15+ 个端点

### 功能覆盖
- ✅ 监督学习 (分类/回归)
- ✅ 无监督学习 (聚类)
- ✅ 强化学习 (Q-Learning/DQN)
- ✅ 数据预处理
- ✅ 参数调优
- ✅ 结果可视化

---

## 🎯 总结

**AutoML 自动机器学习平台** 是一个集教育性、实用性和创新性于一体的机器学习平台。通过手写算法实现，不仅提供了完整的算法实现参考，还构建了用户友好的交互界面，让机器学习变得更加直观和易用。

**核心价值**:
- 🎓 **教育价值**: 深入理解算法原理
- 🛠️ **实用价值**: 快速验证和实验
- 🚀 **创新价值**: 模块化可扩展架构

这个项目展示了从算法原理到工程实现的完整过程，是学习机器学习和全栈开发的优秀案例。
