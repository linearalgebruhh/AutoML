# AutoML Web 平台

基于 Vue 3 + FastAPI 的自动机器学习Web平台，集成了智能算法选择和可视化功能。

## 🚀 项目特性

### 平台界面预览

![AutoML平台界面](./docs/images/整体.png)

*界面展示了数据集选择、算法训练和结果分析功能*

### 后端 (FastAPI)
- **智能任务识别**: 自动检测分类、回归、聚类、文本分类任务
- **十大算法支持**: 完整实现经典机器学习算法
- **异步训练**: 支持后台异步模型训练
- **实时状态**: 提供训练进度和日志的实时更新
- **可视化数据**: 生成丰富的图表数据供前端展示

### 前端 (Vue 3)
- **响应式设计**: 基于 Tailwind CSS 的现代化界面
- **组件化架构**: 模块化的组件设计，易于维护和扩展
- **状态管理**: 使用 Pinia 进行全局状态管理
- **实时可视化**: 基于 ECharts 的交互式图表
- **拖拽上传**: 支持CSV文件的拖拽上传

## 📁 项目结构

```
MLalgorithms/
├── datasets/               # 内置数据集目录
│   ├── Iris.csv
│   ├── poem.csv
│   └── ...
├── web/
│   ├── backend/           # FastAPI 后端
│   │   ├── main.py        # 主应用文件（FastAPI 应用入口）
│   │   ├── requirements.txt  # Python 依赖
│   │   ├── uploads/       # 上传文件存储目录
│   │   └── app/           # 应用模块
│   │       ├── __init__.py
│   │       ├── algorithms.py      # 算法路由
│   │       ├── algorithms_custom.py  # 手写算法实现
│   │       ├── config.py  # 配置文件
│   │       ├── datasets.py  # 数据集管理
│   │       ├── health.py  # 健康检查
│   │       ├── schemas.py  # 数据模型
│   │       └── training.py # 训练逻辑
│   └── frontend/          # Vue 3 前端
│       ├── src/
│       │   ├── components/  # Vue 组件
│       │   │   ├── charts/  # 图表组件
│       │   │   ├── DatasetSelector.vue
│       │   │   ├── AlgorithmList.vue
│       │   │   ├── VisualCanvas.vue
│       │   │   └── ...
│       │   ├── stores/     # Pinia 状态管理
│       │   ├── views/      # 页面组件
│       │   └── router/     # 路由配置
│       ├── package.json
│       ├── vite.config.js
│       └── tailwind.config.js
└── README.md
```

## 🛠 安装和运行

### 后端安装

```bash
cd web/backend
pip install -r requirements.txt
```

### 前端安装

```bash
cd web/frontend
npm install
```

### 运行项目

#### 启动后端服务
```bash
cd web/backend
python main.py
```
后端服务将在 `http://localhost:8000` 启动

#### 启动前端服务
```bash
cd web/frontend
npm run dev
```
前端服务将在 `http://localhost:5173` 启动

## 🎯 使用指南

### 1. 数据集选择

- **内置数据集**: 选择 Iris 或 Poem 数据集
- **上传数据集**: 拖拽或点击上传CSV文件
- **数据预览**: 查看数据集的前10行数据

#### 数据预览
![数据预览-多变量分析](./docs/images/2数据预览.png)

![数据预览-单变量分析](./docs/images/2.1数据预览-单变量分析.png)

![数据预览-多变量分析](./docs/images/2.2数据预览-多变量分析.png)

### 2. 数据集划分

![数据集划分](./docs/images/3数据集划分.png)

- **训练集/验证集/测试集**: 设置数据集划分比例
- **随机种子**: 设置随机数种子保证可复现性
- **分层采样**: 分类任务自动进行分层采样

### 3. 数据预处理

![数据预处理](./docs/images/4数据预处理.png)

- **特征选择**: 选择用于训练的特征列
- **目标变量**: 选择预测目标
- **预处理选项**: 标准化、缺失值处理等

### 4. 算法配置

#### 算法选择

![算法选择](./docs/images/5算法选择.png)

- **算法选择**: 从可用算法中选择适合的模型
- 支持分类、回归、聚类等多种任务类型

#### 参数调优

![参数调优](./docs/images/6参数调优.png)

- **超参数调优**: 动态调整算法参数
- **实时调参**: 开启实时模式自动训练
- **参数说明**: 每个参数都有详细的说明和帮助信息

### 5. 模型训练
- **开始训练**: 点击训练按钮开始模型训练
- **实时监控**: 查看训练进度和日志
- **结果展示**: 训练完成后查看性能指标

### 6. 可视化分析

![结果分析](./docs/images/7结果分析.png)

- **散点图**: 查看数据分布和预测结果
- **混淆矩阵**: 分析分类性能
- **性能指标**: 查看详细的评估指标
- **训练历史**: 查看损失曲线、准确率曲线等训练过程

## 🔧 API 接口

### 数据集管理
- `GET /datasets` - 获取数据集列表
- `POST /datasets/upload` - 上传CSV数据集

### 模型训练
- `POST /train` - 开始模型训练
- `GET /train/{training_id}/status` - 获取训练状态
- `GET /train/{training_id}/visual` - 获取可视化数据

### 健康检查
- `GET /health` - 服务健康检查

## 📊 支持的算法

### 分类算法
- 逻辑回归 (Logistic Regression)
- 支持向量机 (SVM)
- K近邻 (K-Nearest Neighbors)
- 决策树 (Decision Tree)
- 随机森林 (Random Forest)
- 朴素贝叶斯 (Naive Bayes)
- 梯度提升 (Gradient Boosting)

### 回归算法
- 线性回归 (Linear Regression)
- 支持向量回归 (SVR)
- K近邻回归 (KNN Regressor)
- 决策树回归 (Decision Tree Regressor)
- 随机森林回归 (Random Forest Regressor)
- 梯度提升回归 (Gradient Boosting Regressor)

### 聚类算法
- K-Means 聚类

### 文本分类
- 朴素贝叶斯 (文本)
- 逻辑回归 (文本)
- 支持向量机 (文本)
- 随机森林 (文本)

## 🎨 可视化功能

### 图表类型
- **散点图**: 数据分布、预测结果、聚类结果
- **混淆矩阵**: 分类性能分析
- **性能指标**: 准确率、精确率、召回率、F1分数等
- **学习曲线**: 训练过程可视化（规划中）

### 交互功能
- 图表缩放和平移
- 数据点悬停显示详细信息
- 图表导出功能
- 响应式布局

## 🔄 实时功能

### 训练监控
- 实时训练进度显示
- 训练日志实时更新
- 训练状态自动刷新

### 实时调参
- 超参数实时调整
- 自动触发重新训练
- 节流控制避免频繁请求

## 🚀 部署说明

### 生产环境部署

#### 后端部署
```bash
# 使用 Gunicorn 部署
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

#### 前端部署
```bash
# 构建生产版本
npm run build

# 部署到静态文件服务器
# 将 dist 目录内容部署到 Web 服务器
```

### Docker 部署
```dockerfile
# 后端 Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📝 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [Vue.js](https://vuejs.org/) - 渐进式 JavaScript 框架
- [FastAPI](https://fastapi.tiangolo.com/) - 现代、快速的 Web 框架
- [scikit-learn](https://scikit-learn.org/) - 机器学习库
- [ECharts](https://echarts.apache.org/) - 数据可视化库
- [Tailwind CSS](https://tailwindcss.com/) - 实用优先的 CSS 框架
