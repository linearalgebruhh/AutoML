from fastapi import APIRouter, UploadFile, File, HTTPException
import pandas as pd
import uuid
import csv
import io
import re
from pathlib import Path
from app.schemas import DatasetInfo
from app.config import datasets, builtin_datasets, upload_dir, logger

router = APIRouter()

def get_dataset_path(dataset_id: str) -> Path:
    """
    根据数据集ID获取数据集文件的绝对路径
    
    Args:
        dataset_id: 数据集ID
        
    Returns:
        Path对象，指向数据集CSV文件
        
    Raises:
        ValueError: 如果数据集ID不存在
        FileNotFoundError: 如果数据集文件不存在
    """
    if dataset_id not in datasets:
        raise ValueError(f"数据集不存在: {dataset_id}")
    
    if dataset_id in builtin_datasets:
        # 内置数据集：使用配置中的绝对路径
        dataset_path = Path(builtin_datasets[dataset_id]["path"])
    else:
        # 上传的数据集：使用上传目录
        dataset_path = upload_dir / f"{dataset_id}.csv"
    
    if not dataset_path.exists():
        raise FileNotFoundError(f"数据集文件不存在: {dataset_path}")
    
    return dataset_path

async def load_builtin_datasets():
    """启动时加载内置数据集"""
    logger.info(f"开始加载内置数据集，共 {len(builtin_datasets)} 个")
    loaded_count = 0
    
    for dataset_id, info in builtin_datasets.items():
        try:
            dataset_path = Path(info["path"])
            logger.info(f"检查数据集 {dataset_id}: 路径={dataset_path}, 是否存在={dataset_path.exists()}")
            
            if dataset_path.exists():
                df = pd.read_csv(dataset_path)
                features = [col for col in df.columns if col != 'Id']
                
                # 自动检测任务类型和目标列
                try:
                    detected_task_type = _analyze_task_type(df)
                    detected_target = _get_target_column(df, detected_task_type) if detected_task_type else None
                    logger.info(f"📊 数据集 {dataset_id} 检测结果: task_type={detected_task_type}, target_column={detected_target}")
                except Exception as e:
                    logger.warning(f"⚠️ 数据集 {dataset_id} 任务类型检测失败: {e}")
                    detected_task_type = None
                    detected_target = None
                
                datasets[dataset_id] = DatasetInfo(
                    id=dataset_id,
                    name=info["name"],
                    shape=(df.shape[0], df.shape[1]),
                    features=features,
                    target_column=detected_target,  # 使用检测到的目标列
                    task_type=detected_task_type,    # 使用检测到的任务类型
                    preview=df.head(50).to_dict('records')
                )
                loaded_count += 1
                logger.info(f"✅ 成功加载数据集: {info['name']} (ID: {dataset_id}) - 路径: {dataset_path} - 形状: {df.shape} - 任务类型: {detected_task_type}")
            else:
                logger.warning(f"⚠️ 数据集文件不存在: {dataset_id} - {dataset_path}")
        except Exception as e:
            logger.error(f"❌ 加载数据集 {dataset_id} 失败: {e}", exc_info=True)
    
    logger.info(f"数据集加载完成，成功加载 {loaded_count}/{len(builtin_datasets)} 个数据集")
    logger.info(f"当前datasets字典中的键: {list(datasets.keys())}")

@router.get("/", response_model=dict)
async def get_datasets():
    return datasets

@router.get("/{dataset_id}/preview")
async def get_dataset_preview(dataset_id: str, rows: int = 5):
    """获取数据集前几行预览"""
    logger.info(f"收到预览请求: dataset_id={dataset_id}, rows={rows}")
    logger.info(f"当前datasets字典中的键: {list(datasets.keys())}")
    logger.info(f"builtin_datasets字典中的键: {list(builtin_datasets.keys())}")
    
    if dataset_id not in datasets:
        error_msg = f"数据集 '{dataset_id}' 不存在。可用数据集: {list(datasets.keys())}"
        logger.error(error_msg)
        raise HTTPException(status_code=404, detail=error_msg)
    
    dataset_info = datasets[dataset_id]
    
    try:
        # 使用统一的路径获取函数
        dataset_path = get_dataset_path(dataset_id)
        logger.info(f"读取数据集: {dataset_id}, 路径: {dataset_path}")
        
        # 读取CSV文件
        df = pd.read_csv(dataset_path)
        
        # 返回指定行数数据，限制最大行数为1000
        max_rows = min(rows, 1000)
        preview_data = df.head(max_rows).to_dict('records')
        
        logger.info(f"成功读取数据集 {dataset_id}: {df.shape[0]} 行 × {df.shape[1]} 列，返回前 {len(preview_data)} 行")
        
        return {
            "dataset_id": dataset_id,
            "preview": preview_data,
            "columns": df.columns.tolist(),
            "shape": df.shape,
            "dtypes": df.dtypes.to_dict()
        }
    except FileNotFoundError as e:
        logger.error(f"数据集文件未找到: {e}")
        raise HTTPException(status_code=404, detail=f"数据集文件未找到: {str(e)}")
    except Exception as e:
        logger.error(f"获取数据集预览失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取预览失败: {str(e)}")

@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    """上传CSV数据集"""
    try:
        # 检查文件类型
        if not file.filename or not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="只支持CSV文件")
        
        # 检查文件大小（限制为10MB）
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
        
        # 生成唯一ID和文件路径
        dataset_id = str(uuid.uuid4())
        file_path = upload_dir / f"{dataset_id}.csv"
        
        # 保存文件
        file_path.write_bytes(content)
        
        # 读取和解析CSV文件
        try:
            # 尝试不同的编码方式
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            df = None
            
            for encoding in encodings:
                try:
                    # 使用新的回退解析方法
                    df = _parse_csv_with_fallback(file_path, encoding)
                    break
                except Exception as e:
                    logger.warning(f"编码 {encoding} 解析失败: {e}")
                    continue
            
            if df is None:
                raise HTTPException(status_code=400, detail="无法解析CSV文件，请检查文件编码")
            
            # 检查数据是否为空
            if df.empty:
                raise HTTPException(status_code=400, detail="CSV文件为空")
            
            # 数据预处理
            df = _preprocess_dataframe(df)
            # 应用数据类型转换，确保数值类型被正确识别
            df = _convert_data_types(df)
            
            # 检查预处理后的数据
            if df.empty:
                raise HTTPException(status_code=400, detail="预处理后数据为空，请检查数据格式")
            
            # 不进行任务类型识别，让用户自主选择
            features = [col for col in df.columns]
            
            # 生成数据集信息（不包含任务类型和目标列）
            dataset_info = DatasetInfo(
                id=dataset_id,
                name=file.filename,
                shape=(df.shape[0], df.shape[1]),
                features=features,
                target_column=None,  # 不自动识别目标列
                task_type=None,      # 不自动识别任务类型
                preview=df.head(50).to_dict('records')
            )
            
            # 存储数据集信息
            datasets[dataset_id] = dataset_info
            
            logger.info(f"成功上传数据集: {file.filename}, ID: {dataset_id}, 形状: {df.shape}")
            
            return {
                "dataset_id": dataset_id, 
                "message": "上传成功", 
                "dataset_info": dataset_info,
                "file_size": len(content),
                "encoding": encoding if 'encoding' in locals() else 'utf-8'
            }
            
        except pd.errors.EmptyDataError:
            raise HTTPException(status_code=400, detail="CSV文件为空")
        except pd.errors.ParserError as e:
            raise HTTPException(status_code=400, detail=f"CSV文件解析错误: {str(e)}")
        except Exception as e:
            logger.error(f"解析CSV文件失败: {e}")
            raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传数据集失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

@router.delete("/{dataset_id}")
async def delete_dataset(dataset_id: str):
    """删除上传的数据集"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="数据集不存在")
    
    # 检查是否为内置数据集
    if dataset_id in builtin_datasets:
        raise HTTPException(status_code=400, detail="不能删除内置数据集")
    
    try:
        # 删除文件
        file_path = upload_dir / f"{dataset_id}.csv"
        if file_path.exists():
            file_path.unlink()
        
        # 从内存中删除数据集信息
        dataset_name = datasets[dataset_id].name
        del datasets[dataset_id]
        
        logger.info(f"成功删除数据集: {dataset_name}, ID: {dataset_id}")
        
        return {"message": f"数据集 {dataset_name} 删除成功"}
        
    except Exception as e:
        logger.error(f"删除数据集失败: {e}")
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")

@router.get("/{dataset_id}/info")
async def get_dataset_info(dataset_id: str):
    """获取数据集详细信息"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="数据集不存在")
    
    dataset_info = datasets[dataset_id]
    
    try:
        # 使用统一的路径获取函数
        dataset_path = get_dataset_path(dataset_id)
        df = pd.read_csv(dataset_path)
        
        # 计算数据统计信息
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        stats = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "numeric_columns": len(numeric_cols),
            "categorical_columns": len(categorical_cols),
            "missing_values": df.isnull().sum().sum(),
            "duplicate_rows": df.duplicated().sum()
        }
        
        # 数值列统计
        numeric_stats = {}
        for col in numeric_cols:
            numeric_stats[col] = {
                "mean": float(df[col].mean()) if not df[col].isnull().all() else None,
                "std": float(df[col].std()) if not df[col].isnull().all() else None,
                "min": float(df[col].min()) if not df[col].isnull().all() else None,
                "max": float(df[col].max()) if not df[col].isnull().all() else None,
                "missing_count": int(df[col].isnull().sum())
            }
        
        # 分类列统计
        categorical_stats = {}
        for col in categorical_cols:
            categorical_stats[col] = {
                "unique_count": int(df[col].nunique()),
                "most_frequent": str(df[col].mode().iloc[0]) if not df[col].mode().empty else None,
                "missing_count": int(df[col].isnull().sum())
            }
        
        return {
            "dataset_info": dataset_info,
            "statistics": stats,
            "numeric_statistics": numeric_stats,
            "categorical_statistics": categorical_stats
        }
        
    except Exception as e:
        logger.error(f"获取数据集信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取信息失败: {str(e)}")

@router.get("/{dataset_id}/analysis")
async def get_dataset_analysis(dataset_id: str):
    """获取数据集基础信息（不进行任务类型识别）"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="数据集不存在")
    
    try:
        # 使用统一的路径获取函数
        dataset_path = get_dataset_path(dataset_id)
        df = pd.read_csv(dataset_path)
        
        # 只返回基础统计信息，不进行任务类型识别
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        analysis_result = {
            "columns": len(df.columns),
            "rows": len(df),
            "numeric_columns": len(numeric_cols),
            "categorical_columns": len(categorical_cols),
            "data_types": {col: str(df[col].dtype) for col in df.columns},
            "missing_values": {col: int(df[col].isnull().sum()) for col in df.columns},
            "unique_values": {col: int(df[col].nunique()) for col in df.columns},
            "message": "请在前端自主选择算法类型，系统不进行自动识别"
        }
        
        return {
            "dataset_id": dataset_id,
            "analysis": analysis_result
        }
        
    except Exception as e:
        logger.error(f"获取数据集信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取信息失败: {str(e)}")

@router.get("/{dataset_id}/visualization")
async def get_dataset_visualization(dataset_id: str, viz_type: str = "univariate"):
    """获取数据集可视化数据"""
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="数据集不存在")
    
    try:
        # 使用统一的路径获取函数
        dataset_path = get_dataset_path(dataset_id)
        
        # 对于上传的数据集，需要应用与上传时相同的预处理
        # 判断是否为上传的数据集（UUID格式）
        is_uploaded = re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', dataset_id)
        
        if is_uploaded:
            # 上传的数据集：使用与上传时相同的解析方法
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            df = None
            
            for encoding in encodings:
                try:
                    df = _parse_csv_with_fallback(dataset_path, encoding)
                    if df is not None:
                        break
                except Exception as e:
                    logger.warning(f"编码 {encoding} 解析失败: {e}")
                    continue
            
            if df is None:
                raise HTTPException(status_code=400, detail="无法解析CSV文件")
            
            # 应用与上传时相同的预处理
            df = _preprocess_dataframe(df)
            # 应用数据类型转换
            df = _convert_data_types(df)
        else:
            # 内置数据集：直接读取
            df = pd.read_csv(dataset_path)
            # 对于内置数据集也进行基础的类型转换
            df = _convert_data_types(df)
        
        if viz_type == "univariate":
            # 单变量分析
            viz_data = _generate_univariate_visualization(df)
        elif viz_type == "multivariate":
            # 多变量分析
            viz_data = _generate_multivariate_visualization(df)
        else:
            raise HTTPException(status_code=400, detail="不支持的可视化类型")
        
        return {
            "dataset_id": dataset_id,
            "visualization_type": viz_type,
            "data": viz_data
        }
        
    except Exception as e:
        logger.error(f"获取数据集可视化失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"获取可视化失败: {str(e)}")

# ======= 工具函数 =======
import numpy as np

def _analyze_task_type(df: pd.DataFrame) -> str:
    """分析数据集的任务类型"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # 检查是否有文本数据
    for col in categorical_cols:
        sample_values = df[col].dropna().astype(str)
        if any(len(str(val)) > 50 for val in sample_values.head(10)):
            return 'text_classification'
    
    # 检查是否有强化学习特征（状态、动作、奖励列）
    if any(col.lower() in ['state', 'action', 'reward', 'episode'] for col in df.columns):
        return 'reinforcement_learning'
    
    # 检查目标变量
    if len(categorical_cols) > 0:
        target = categorical_cols[-1]
        unique_ratio = df[target].nunique() / len(df)
        return 'classification' if unique_ratio < 0.05 else 'regression'
    else:
        return 'clustering'

def _analyze_dataset_detailed(df: pd.DataFrame) -> dict:
    """详细分析数据集，返回结构化的分析结果"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # 基础统计信息
    result = {
        "columns": len(df.columns),
        "rows": len(df),
        "numeric_columns": len(numeric_cols),
        "categorical_columns": len(categorical_cols),
        "has_label": False,
        "label_type": None,
        "possible_task": "可能是无监督任务",
        "target_column": None,
        "data_types": {},
        "missing_values": {},
        "unique_values": {}
    }
    
    # 分析数据类型
    for col in df.columns:
        result["data_types"][col] = str(df[col].dtype)
        result["missing_values"][col] = int(df[col].isnull().sum())
        result["unique_values"][col] = int(df[col].nunique())
    
    # 首先检查是否为强化学习任务
    rl_indicators = _check_reinforcement_learning(df)
    if rl_indicators:
        result["possible_task"] = "可能是强化学习任务"
        result["has_label"] = False
        result["label_type"] = None
        result["target_column"] = None
    else:
        # 检查目标列（标签列）
        target_candidates = _find_target_columns(df)
        
        if target_candidates:
            result["has_label"] = True
            target_col = target_candidates[0]  # 选择第一个候选
            result["target_column"] = target_col
            
            # 分析目标列类型
            if target_col in numeric_cols:
                # 数值型目标列
                unique_ratio = df[target_col].nunique() / len(df)
                if unique_ratio < 0.1:  # 少于10%的唯一值，可能是分类
                    result["label_type"] = "离散"
                    result["possible_task"] = "可能是分类任务"
                else:
                    result["label_type"] = "连续"
                    result["possible_task"] = "可能是回归任务"
            else:
                # 分类型目标列
                result["label_type"] = "离散"
                result["possible_task"] = "可能是分类任务"
        else:
            # 没有明确的目标列
            result["possible_task"] = "可能是无监督任务"
    
    return result

def _find_target_columns(df: pd.DataFrame) -> list:
    """查找可能的目标列"""
    target_candidates = []
    
    # 扩展的目标列名称模式
    target_patterns = [
        # 英文模式
        'target', 'label', 'y', 'class', 'category', 'outcome', 'result', 
        'response', 'dependent', 'prediction', 'output', 'value',
        # 中文模式
        '目标', '标签', '类别', '分类', '结果', '预测', '响应', '因变量', '输出', '值',
        # 其他常见模式
        'type', 'group', 'cluster', 'status', 'level', 'grade', 'score',
        '类型', '组别', '聚类', '状态', '等级', '分数'
    ]
    
    for col in df.columns:
        col_lower = col.lower().strip()
        
        # 直接匹配目标列名称
        if any(pattern in col_lower for pattern in target_patterns):
            target_candidates.append(col)
            continue
            
        # 检查是否为最后一列且是分类或数值型
        if col == df.columns[-1]:
            if df[col].dtype in ['object', 'category'] or df[col].dtype.name.startswith('int') or df[col].dtype.name.startswith('float'):
                target_candidates.append(col)
    
    # 如果没有找到明确的目标列，尝试其他策略
    if not target_candidates:
        # 检查是否有明显的ID列（通常不是目标列）
        id_patterns = ['id', 'index', '序号', '编号', 'unnamed']
        non_id_cols = [col for col in df.columns if not any(pattern in col.lower() for pattern in id_patterns)]
        
        if non_id_cols:
            # 选择第一个非ID列作为候选
            target_candidates.append(non_id_cols[0])
    
    return target_candidates

def _check_reinforcement_learning(df: pd.DataFrame) -> bool:
    """检查是否为强化学习任务"""
    rl_keywords = [
        # 英文关键词
        'state', 'action', 'reward', 'episode', 'step', 'agent', 'environment',
        'observation', 'policy', 'value', 'q_value', 'return', 'discount',
        # 中文关键词
        '状态', '动作', '奖励', '回合', '步骤', '智能体', '环境',
        '观察', '策略', '价值', '回报', '折扣'
    ]
    
    # 检查列名中是否包含强化学习关键词
    rl_indicators = 0
    for col in df.columns:
        col_lower = col.lower().strip()
        if any(keyword in col_lower for keyword in rl_keywords):
            rl_indicators += 1
    
    # 如果有2个或以上的强化学习关键词，认为是强化学习任务
    return rl_indicators >= 2

def _parse_csv_with_fallback(file_path: Path, encoding: str) -> pd.DataFrame:
    """使用多种方法解析CSV文件"""
    methods = [
        # 方法1: 尝试分号分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=';', quotechar='"'),
        
        # 方法2: 尝试逗号分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=',', quotechar='"'),
        
        # 方法3: 自动检测分隔符
        lambda: pd.read_csv(file_path, encoding=encoding, sep=None, engine='python'),
        
        # 方法4: 手动解析第一行获取列名
        lambda: _parse_csv_manually(file_path, encoding),
        
        # 方法5: 使用csv模块预处理
        lambda: _parse_csv_with_csv_module(file_path, encoding)
    ]
    
    for i, method in enumerate(methods):
        try:
            df = method()
            if not df.empty and len(df.columns) > 1:  # 确保有多列
                logger.info(f"CSV解析成功，使用方法 {i+1}")
                return df
            elif not df.empty and len(df.columns) == 1:
                # 如果只有一列，可能是分隔符错误，继续尝试下一个方法
                logger.warning(f"方法 {i+1} 只解析出1列，可能是分隔符错误，尝试下一个方法")
                continue
        except Exception as e:
            logger.warning(f"CSV解析方法 {i+1} 失败: {e}")
            continue
    
    raise ValueError("所有CSV解析方法都失败了")

def _parse_csv_manually(file_path: Path, encoding: str) -> pd.DataFrame:
    """手动解析CSV文件，处理复杂的列名"""
    with open(file_path, 'r', encoding=encoding) as f:
        # 读取第一行获取列名
        first_line = f.readline().strip()
        
        # 手动解析列名，处理分号和引号
        columns = []
        current_col = ""
        in_quotes = False
        quote_char = None
        
        for char in first_line:
            if char in ['"', "'"] and not in_quotes:
                in_quotes = True
                quote_char = char
            elif char == quote_char and in_quotes:
                in_quotes = False
                quote_char = None
            elif char == ';' and not in_quotes:
                columns.append(current_col.strip().strip('"\''))
                current_col = ""
            else:
                current_col += char
        
        # 添加最后一个列名
        if current_col:
            columns.append(current_col.strip().strip('"\''))
        
        # 清理列名
        cleaned_columns = []
        for col in columns:
            col = col.strip().strip('"\'')
            col = col.replace(' ', '_').replace(';', '_').replace(',', '_')
            if not col:
                col = f"column_{len(cleaned_columns)}"
            cleaned_columns.append(col)
        
        # 使用清理后的列名重新读取数据
        df = pd.read_csv(file_path, encoding=encoding, sep=';', names=cleaned_columns, skiprows=1)
        return df

def _parse_csv_with_csv_module(file_path: Path, encoding: str) -> pd.DataFrame:
    """使用csv模块预处理数据"""
    rows = []
    with open(file_path, 'r', encoding=encoding, newline='') as f:
        # 尝试不同的分隔符
        for sep in [';', ',', '\t']:
            f.seek(0)
            try:
                reader = csv.reader(f, delimiter=sep, quotechar='"')
                rows = list(reader)
                if len(rows) > 1:  # 至少有标题行和一行数据
                    break
            except:
                continue
    
    if not rows:
        raise ValueError("无法解析CSV文件")
    
    # 清理列名
    headers = rows[0]
    cleaned_headers = []
    for header in headers:
        header = header.strip().strip('"\'')
        header = header.replace(' ', '_').replace(';', '_').replace(',', '_')
        if not header:
            header = f"column_{len(cleaned_headers)}"
        cleaned_headers.append(header)
    
    # 创建DataFrame
    data = rows[1:] if len(rows) > 1 else []
    df = pd.DataFrame(data, columns=cleaned_headers)
    
    # 尝试转换数据类型
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col], errors='ignore')
        except:
            pass
    
    return df

def _convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """智能转换数据类型，确保数值类型被正确识别"""
    df = df.copy()
    
    for col in df.columns:
        try:
            # 跳过已经是数值类型的列
            if pd.api.types.is_numeric_dtype(df[col]):
                continue
            
            # 跳过明显是分类的列（唯一值数量很少且都是字符串）
            col_length = len(df[col])
            if col_length > 0:
                unique_ratio = df[col].nunique() / col_length
                if unique_ratio < 0.1 and df[col].dtype == 'object':
                    # 可能是分类变量，不转换
                    continue
            
            # 尝试转换为数值类型
            # 先检查是否大部分值可以转换为数字
            non_null_values = df[col].dropna()
            if len(non_null_values) == 0:
                continue
            
            # 尝试转换为数值
            numeric_series = pd.to_numeric(non_null_values.astype(str), errors='coerce')
            numeric_count = numeric_series.notna().sum()
            
            # 如果超过80%的值可以转换为数字，则转换该列
            if numeric_count / len(non_null_values) > 0.8:
                converted = pd.to_numeric(df[col], errors='coerce')
                # 检查转换后是否有有效的数值
                if converted.notna().sum() > 0:
                    df[col] = converted
                    logger.debug(f"列 {col} 已转换为数值类型 ({numeric_count}/{len(non_null_values)} 个值)")
        except Exception as e:
            # 如果转换失败，保持原类型
            logger.warning(f"转换列 {col} 的数据类型失败: {e}")
            continue
    
    return df

def _preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """数据预处理"""
    # 删除完全空的行和列
    df = df.dropna(how='all').dropna(axis=1, how='all')
    
    # 处理列名 - 更全面的清理
    def clean_column_name(col, index=0):
        if isinstance(col, str):
            # 去除前后空格和特殊字符
            col = col.strip()
            # 去除引号
            col = col.strip('"\'')
            # 替换特殊字符为下划线
            col = col.replace(';', '_').replace(',', '_').replace(' ', '_')
            # 去除多余的下划线
            col = '_'.join([part for part in col.split('_') if part])
            # 确保列名不为空
            if not col:
                col = f"column_{index}"
        return col
    
    # 清理列名
    df.columns = [clean_column_name(col, i) for i, col in enumerate(df.columns)]
    
    # 处理重复列名
    seen = {}
    new_columns = []
    for col in df.columns:
        if col in seen:
            seen[col] += 1
            new_columns.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            new_columns.append(col)
    df.columns = new_columns
    
    # 处理ID列（通常不需要用于训练）
    id_columns = [col for col in df.columns if col.lower() in ['id', 'index', '序号', 'unnamed_0']]
    if id_columns:
        df = df.drop(columns=id_columns)
    
    # 确保至少有一列数据
    if df.empty or len(df.columns) == 0:
        raise ValueError("预处理后数据为空")
    
    return df

def _get_target_column(df: pd.DataFrame, task_type: str):
    if task_type == 'text_classification':
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            sample_values = df[col].dropna().astype(str)
            if not any(len(str(val)) > 50 for val in sample_values.head(10)):
                return col
    elif task_type == 'classification':
        categorical_cols = df.select_dtypes(include=['object']).columns
        return categorical_cols[-1] if len(categorical_cols) > 0 else None
    elif task_type == 'regression':
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        return numeric_cols[-1] if len(numeric_cols) > 0 else None
    elif task_type == 'reinforcement_learning':
        # 强化学习通常没有明确的目标列，返回None
        return None
    return None

def _generate_univariate_visualization(df: pd.DataFrame) -> dict:
    """生成单变量可视化数据"""
    viz_data = {
        "bar_charts": [],  # 分类变量的条形图
        "box_plots": []    # 连续变量的箱线图
    }
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # 生成分类变量的条形图数据
    for col in categorical_cols:
        try:
            value_counts = df[col].value_counts().head(20)  # 限制显示前20个类别
            viz_data["bar_charts"].append({
                "column": col,
                "data": [
                    {"category": str(cat), "count": int(count), "percentage": float(count / len(df) * 100)}
                    for cat, count in value_counts.items()
                ],
                "total_categories": int(df[col].nunique()),
                "missing_values": int(df[col].isnull().sum())
            })
        except Exception as e:
            logger.warning(f"生成分类变量 {col} 的条形图失败: {e}")
    
    # 生成连续变量的箱线图数据
    for col in numeric_cols:
        try:
            col_data = df[col].dropna()
            if len(col_data) > 0:
                q1 = float(col_data.quantile(0.25))
                q2 = float(col_data.quantile(0.5))  # 中位数
                q3 = float(col_data.quantile(0.75))
                iqr = q3 - q1
                lower_whisker = float(max(col_data.min(), q1 - 1.5 * iqr))
                upper_whisker = float(min(col_data.max(), q3 + 1.5 * iqr))
                
                # 异常值
                outliers = col_data[(col_data < lower_whisker) | (col_data > upper_whisker)].tolist()
                
                viz_data["box_plots"].append({
                    "column": col,
                    "q1": q1,
                    "q2": q2,  # 中位数
                    "q3": q3,
                    "lower_whisker": lower_whisker,
                    "upper_whisker": upper_whisker,
                    "outliers": [float(x) for x in outliers[:50]],  # 限制异常值数量
                    "outlier_count": len(outliers),
                    "mean": float(col_data.mean()),
                    "std": float(col_data.std()),
                    "missing_values": int(df[col].isnull().sum())
                })
        except Exception as e:
            logger.warning(f"生成数值变量 {col} 的箱线图失败: {e}")
    
    return viz_data

def _generate_multivariate_visualization(df: pd.DataFrame) -> dict:
    """生成多变量可视化数据"""
    viz_data = {
        "correlation_heatmap": None,
        "scatter_plots": []
    }
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    if len(numeric_cols) > 1:
        try:
            # 计算相关性矩阵
            corr_matrix = df[numeric_cols].corr()
            
            # 生成热力图数据
            viz_data["correlation_heatmap"] = {
                "columns": numeric_cols.tolist(),
                "matrix": corr_matrix.values.tolist(),
                "min_correlation": float(corr_matrix.min().min()),
                "max_correlation": float(corr_matrix.max().max())
            }
        except Exception as e:
            logger.warning(f"生成相关性热力图失败: {e}")
    
    # 生成散点图数据（选择前几个数值列）
    if len(numeric_cols) >= 2:
        try:
            # 选择前6个数值列进行两两散点图
            selected_cols = numeric_cols[:6]
            for i, col1 in enumerate(selected_cols):
                for j, col2 in enumerate(selected_cols):
                    if i < j:  # 避免重复和自相关
                        sample_data = df[[col1, col2]].dropna().head(1000)  # 限制数据量
                        viz_data["scatter_plots"].append({
                            "x_column": col1,
                            "y_column": col2,
                            "data": [
                                {"x": float(row[col1]), "y": float(row[col2])}
                                for _, row in sample_data.iterrows()
                            ],
                            "correlation": float(df[col1].corr(df[col2]))
                        })
        except Exception as e:
            logger.warning(f"生成散点图失败: {e}")
    
    return viz_data
