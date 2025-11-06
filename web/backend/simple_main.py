#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版 FastAPI 后端服务
不依赖外部 auto_ml_script，内置核心机器学习功能
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pandas as pd
import numpy as np
import json
import uuid
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
import logging
from datetime import datetime

# 机器学习相关导入
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, mean_squared_error, r2_score, silhouette_score

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AutoML API", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型
class DatasetInfo(BaseModel):
    id: str
    name: str
    shape: tuple
    features: List[str]
    target_column: Optional[str]
    task_type: str
    preview: List[Dict]

class TrainRequest(BaseModel):
    dataset_id: str
    features: List[str]
    label: str
    split_ratios: Dict[str, float]
    algorithm: str
    hyperparams: Dict[str, Any]
    random_seed: int = 42
    shuffle: bool = True

class TrainResponse(BaseModel):
    training_id: str
    status: str
    message: str
    metrics: Optional[Dict] = None
    visualization_data: Optional[Dict] = None

class TrainingStatus(BaseModel):
    training_id: str
    status: str
    progress: float
    message: str
    logs: List[str]
    metrics: Optional[Dict] = None
    visualization_data: Optional[Dict] = None

# 全局存储
datasets = {}
training_jobs = {}
upload_dir = Path("uploads")
upload_dir.mkdir(exist_ok=True)

# 内置数据集
builtin_datasets = {
    "iris": {
        "path": "../../datasets/Iris.csv",
        "name": "Iris 鸢尾花数据集",
        "description": "经典的鸢尾花分类数据集"
    },
    "poem": {
        "path": "../../datasets/poem.csv", 
        "name": "Poem 诗歌数据集",
        "description": "诗歌文本分类数据集"
    }
}

def _analyze_task_type(df: pd.DataFrame) -> str:
    """分析任务类型"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # 检查是否有文本数据
    for col in categorical_cols:
        if df[col].dtype == 'object':
            sample_values = df[col].dropna().astype(str)
            if any(len(str(val)) > 50 for val in sample_values.head(10)):
                return 'text_classification'
    
    # 检查目标变量
    if len(categorical_cols) > 0:
        target = categorical_cols[-1]
        unique_ratio = df[target].nunique() / len(df)
        if unique_ratio < 0.05:
            return 'classification'
        else:
            return 'regression'
    else:
        return 'clustering'

def _get_target_column(df: pd.DataFrame, task_type: str) -> Optional[str]:
    """获取目标列"""
    if task_type == 'text_classification':
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            sample_values = df[col].dropna().astype(str)
            if not any(len(str(val)) > 50 for val in sample_values.head(10)):
                return col
    elif task_type in ['classification', 'regression']:
        if task_type == 'classification':
            categorical_cols = df.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                return categorical_cols[-1]
        else:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                return numeric_cols[-1]
    return None

@app.on_event("startup")
async def startup_event():
    """启动时加载内置数据集"""
    logger.info("正在加载内置数据集...")
    for dataset_id, info in builtin_datasets.items():
        try:
            if Path(info["path"]).exists():
                df = pd.read_csv(info["path"])
                
                task_type = _analyze_task_type(df)
                features = [col for col in df.columns if col != 'Id']
                target_column = _get_target_column(df, task_type)
                
                dataset_info = DatasetInfo(
                    id=dataset_id,
                    name=info["name"],
                    shape=(df.shape[0], df.shape[1]),
                    features=features,
                    target_column=target_column,
                    task_type=task_type,
                    preview=df.head(10).to_dict('records')
                )
                datasets[dataset_id] = dataset_info
                logger.info(f"加载数据集: {info['name']}")
        except Exception as e:
            logger.error(f"加载数据集 {dataset_id} 失败: {e}")

@app.get("/datasets", response_model=Dict[str, DatasetInfo])
async def get_datasets():
    """获取数据集列表"""
    return datasets

@app.post("/datasets/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """上传CSV数据集"""
    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="只支持CSV文件")
        
        dataset_id = str(uuid.uuid4())
        file_path = upload_dir / f"{dataset_id}.csv"
        
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        df = pd.read_csv(file_path)
        task_type = _analyze_task_type(df)
        features = [col for col in df.columns]
        target_column = _get_target_column(df, task_type)
        
        dataset_info = DatasetInfo(
            id=dataset_id,
            name=file.filename,
            shape=(df.shape[0], df.shape[1]),
            features=features,
            target_column=target_column,
            task_type=task_type,
            preview=df.head(10).to_dict('records')
        )
        
        datasets[dataset_id] = dataset_info
        
        return {
            "dataset_id": dataset_id,
            "message": "数据集上传成功",
            "dataset_info": dataset_info
        }
        
    except Exception as e:
        logger.error(f"上传数据集失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

def _get_model(algorithm: str, hyperparams: Dict, task_type: str):
    """获取模型实例"""
    models = {
        'classification': {
            'logistic_regression': LogisticRegression(**hyperparams),
            'svm': SVC(**hyperparams),
            'knn': KNeighborsClassifier(**hyperparams),
            'decision_tree': DecisionTreeClassifier(**hyperparams),
            'random_forest': RandomForestClassifier(**hyperparams),
            'naive_bayes': GaussianNB(**hyperparams),
            'gradient_boosting': GradientBoostingClassifier(**hyperparams)
        },
        'regression': {
            'linear_regression': LinearRegression(**hyperparams),
            'svr': SVR(**hyperparams),
            'knn_regressor': KNeighborsRegressor(**hyperparams),
            'decision_tree_regressor': DecisionTreeRegressor(**hyperparams),
            'random_forest_regressor': RandomForestRegressor(**hyperparams),
            'gradient_boosting_regressor': GradientBoostingRegressor(**hyperparams)
        },
        'clustering': {
            'kmeans': KMeans(**hyperparams)
        }
    }
    return models[task_type][algorithm]

def _calculate_metrics(y_true, y_pred, task_type: str) -> Dict:
    """计算评估指标"""
    if task_type == 'classification':
        return {
            'accuracy': float(accuracy_score(y_true, y_pred)),
            'precision': float(classification_report(y_true, y_pred, output_dict=True)['weighted avg']['precision']),
            'recall': float(classification_report(y_true, y_pred, output_dict=True)['weighted avg']['recall']),
            'f1_score': float(classification_report(y_true, y_pred, output_dict=True)['weighted avg']['f1-score'])
        }
    elif task_type == 'regression':
        return {
            'mse': float(mean_squared_error(y_true, y_pred)),
            'r2_score': float(r2_score(y_true, y_pred)),
            'mae': float(np.mean(np.abs(y_true - y_pred)))
        }
    else:  # clustering
        return {
            'silhouette_score': float(silhouette_score(y_true, y_pred))
        }

def _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, task_type: str) -> Dict:
    """生成可视化数据"""
    visualization_data = {}
    
    if task_type == 'classification':
        if X_train.shape[1] >= 2:
            visualization_data['scatter'] = {
                'points': [
                    {
                        'x': float(X_train[i, 0]),
                        'y': float(X_train[i, 1]),
                        'label': int(y_train[i]),
                        'type': 'train'
                    } for i in range(min(100, len(X_train)))
                ] + [
                    {
                        'x': float(X_test[i, 0]),
                        'y': float(X_test[i, 1]),
                        'label': int(y_test[i]),
                        'pred': int(y_pred[i]),
                        'type': 'test'
                    } for i in range(min(100, len(X_test)))
                ]
            }
        
        cm = confusion_matrix(y_test, y_pred)
        visualization_data['confusion_matrix'] = {
            'matrix': cm.tolist(),
            'labels': [str(i) for i in range(len(cm))]
        }
        
    elif task_type == 'regression':
        visualization_data['scatter'] = {
            'points': [
                {
                    'x': float(y_test[i]),
                    'y': float(y_pred[i]),
                    'type': 'prediction'
                } for i in range(len(y_test))
            ]
        }
        
    else:  # clustering
        if X_train.shape[1] >= 2:
            labels = model.labels_
            visualization_data['scatter'] = {
                'points': [
                    {
                        'x': float(X_train[i, 0]),
                        'y': float(X_train[i, 1]),
                        'cluster': int(labels[i])
                    } for i in range(len(X_train))
                ]
            }
    
    return visualization_data

async def train_model_async(training_id: str, request: TrainRequest):
    """异步训练模型"""
    try:
        training_jobs[training_id]["status"] = "training"
        training_jobs[training_id]["progress"] = 0.1
        training_jobs[training_id]["message"] = "开始训练..."
        training_jobs[training_id]["logs"].append("开始训练模型")
        
        if request.dataset_id not in datasets:
            raise Exception("数据集不存在")
        
        dataset_info = datasets[request.dataset_id]
        
        if request.dataset_id in builtin_datasets:
            df = pd.read_csv(builtin_datasets[request.dataset_id]["path"])
        else:
            df = pd.read_csv(upload_dir / f"{request.dataset_id}.csv")
        
        training_jobs[training_id]["progress"] = 0.3
        training_jobs[training_id]["logs"].append("数据加载完成")
        
        if request.label in df.columns:
            feature_cols = [col for col in request.features if col in df.columns and col != request.label]
            X = df[feature_cols]
            y = df[request.label]
            
            X = X.fillna(X.mean() if X.select_dtypes(include=[np.number]).shape[1] > 0 else X.mode().iloc[0])
            y = y.fillna(y.mode().iloc[0] if y.dtype == 'object' else y.mean())
            
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X.select_dtypes(include=[np.number]))
            
            if y.dtype == 'object':
                label_encoder = LabelEncoder()
                y_encoded = label_encoder.fit_transform(y)
            else:
                y_encoded = y.values
            
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y_encoded, 
                test_size=request.split_ratios.get("test", 0.2),
                random_state=request.random_seed,
                stratify=y_encoded if dataset_info.task_type == 'classification' else None
            )
            
            training_jobs[training_id]["progress"] = 0.5
            training_jobs[training_id]["logs"].append("数据预处理完成")
            
            model = _get_model(request.algorithm, request.hyperparams, dataset_info.task_type)
            model.fit(X_train, y_train)
            
            training_jobs[training_id]["progress"] = 0.7
            training_jobs[training_id]["logs"].append("模型训练完成")
            
            y_pred = model.predict(X_test)
            metrics = _calculate_metrics(y_test, y_pred, dataset_info.task_type)
            
            training_jobs[training_id]["progress"] = 0.8
            training_jobs[training_id]["logs"].append("模型评估完成")
            
            visualization_data = _generate_visualization_data(
                X_train, X_test, y_train, y_test, y_pred, model, dataset_info.task_type
            )
            
            training_jobs[training_id]["progress"] = 1.0
            training_jobs[training_id]["status"] = "completed"
            training_jobs[training_id]["message"] = "训练完成"
            training_jobs[training_id]["metrics"] = metrics
            training_jobs[training_id]["visualization_data"] = visualization_data
            training_jobs[training_id]["logs"].append("训练成功完成")
            
        else:
            raise Exception(f"目标列 '{request.label}' 不存在")
            
    except Exception as e:
        logger.error(f"训练失败: {e}")
        training_jobs[training_id]["status"] = "failed"
        training_jobs[training_id]["message"] = f"训练失败: {str(e)}"
        training_jobs[training_id]["logs"].append(f"错误: {str(e)}")

@app.post("/train", response_model=TrainResponse)
async def train_model(request: TrainRequest, background_tasks: BackgroundTasks):
    """开始训练模型"""
    training_id = str(uuid.uuid4())
    
    training_jobs[training_id] = TrainingStatus(
        training_id=training_id,
        status="pending",
        progress=0.0,
        message="等待开始",
        logs=[],
        metrics=None,
        visualization_data=None
    )
    
    background_tasks.add_task(train_model_async, training_id, request)
    
    return TrainResponse(
        training_id=training_id,
        status="pending",
        message="训练任务已创建",
        metrics=None,
        visualization_data=None
    )

@app.get("/train/{training_id}/status", response_model=TrainingStatus)
async def get_training_status(training_id: str):
    """获取训练状态"""
    if training_id not in training_jobs:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    
    return training_jobs[training_id]

@app.get("/train/{training_id}/visual")
async def get_visualization_data(training_id: str):
    """获取可视化数据"""
    if training_id not in training_jobs:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    
    job = training_jobs[training_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="训练尚未完成")
    
    return job.visualization_data

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
