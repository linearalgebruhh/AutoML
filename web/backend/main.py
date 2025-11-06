#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import logging
from datetime import datetime

from app.datasets import router as datasets_router
from app.training import router as training_router
from app.health import router as health_router
from app.algorithms import router as algorithms_router
from app.config import upload_dir, logger

app = FastAPI(title="AutoML API", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由注册
app.include_router(datasets_router, prefix="/datasets")
app.include_router(training_router, prefix="/train")
app.include_router(health_router, prefix="/health")
app.include_router(algorithms_router, prefix="/algorithms")

# 创建上传目录
upload_dir.mkdir(exist_ok=True)

@app.on_event("startup")
async def startup_event():
    from app.datasets import load_builtin_datasets
    from app.config import datasets
    logger.info("=" * 60)
    logger.info("启动服务，开始加载内置数据集...")
    logger.info("=" * 60)
    await load_builtin_datasets()
    logger.info(f"启动完成，当前已加载 {len(datasets)} 个数据集")
    logger.info(f"数据集ID列表: {list(datasets.keys())}")
    logger.info("=" * 60)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
