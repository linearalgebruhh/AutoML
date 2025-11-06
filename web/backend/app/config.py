import logging
from pathlib import Path
import os

logger = logging.getLogger("AutoML_API")
logging.basicConfig(level=logging.INFO)

# 获取项目根目录（从 web/backend/app/config.py 向上到项目根目录）
# config.py 在 web/backend/app/，需要回到 MLalgorithms/
current_file = Path(__file__).resolve()  # web/backend/app/config.py
backend_dir = current_file.parent.parent  # web/backend/
web_dir = backend_dir.parent  # web/
project_root = web_dir.parent  # MLalgorithms/

upload_dir = backend_dir / "uploads"

# 全局存储
datasets = {}
training_jobs = {}

# 内置数据集路径 - 使用项目根目录下的datasets文件夹
datasets_dir = project_root / "datasets"

builtin_datasets = {
    "iris": {
        "path": str(datasets_dir / "Iris.csv"),
        "name": "Iris 鸢尾花数据集",
        "description": "经典的鸢尾花分类数据集"
    },
    "poem": {
        "path": str(datasets_dir / "poem.csv"),
        "name": "Poem 诗歌数据集",
        "description": "诗歌文本分类数据集"
    },
    "wine_red": {
        "path": str(datasets_dir / "winequality-red.csv"),
        "name": "红酒质量数据集",
        "description": "红酒质量回归数据集"
    },
    "wine_white": {
        "path": str(datasets_dir / "winequality-white.csv"),
        "name": "白酒质量数据集",
        "description": "白酒质量回归数据集"
    }
}

# 记录路径信息用于调试
logger.info(f"项目根目录: {project_root}")
logger.info(f"数据集目录: {datasets_dir}")
logger.info(f"上传目录: {upload_dir}")
