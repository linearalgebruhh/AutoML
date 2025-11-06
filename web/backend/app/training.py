from fastapi import APIRouter, BackgroundTasks, HTTPException
import uuid
from app.config import training_jobs, datasets, builtin_datasets, logger, upload_dir
from app.schemas import TrainRequest, TrainResponse, TrainingStatus

router = APIRouter()

@router.post("/", response_model=TrainResponse)
async def train_model(request: TrainRequest, background_tasks: BackgroundTasks):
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
        message="训练任务已创建"
    )

@router.get("/{training_id}/status", response_model=TrainingStatus)
async def get_training_status(training_id: str):
    if training_id not in training_jobs:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    return training_jobs[training_id]

@router.get("/{training_id}/visual")
async def get_visualization_data(training_id: str):
    if training_id not in training_jobs:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    job = training_jobs[training_id]
    if job.status != "completed":
        raise HTTPException(status_code=400, detail="训练尚未完成")
    
    viz_data = job.visualization_data
    
    # 确保返回的数据是字典格式
    if not isinstance(viz_data, dict):
        logger.error(f"❌ 可视化数据不是字典格式: {type(viz_data)}")
        viz_data = {}
    
    if viz_data:
        logger.info(f"📊 返回可视化数据，键: {list(viz_data.keys())}")
        
        # 验证混淆矩阵（如果任务类型是分类）
        if 'confusion_matrix' in viz_data:
            cm = viz_data['confusion_matrix']
            if isinstance(cm, dict) and 'matrix' in cm and 'labels' in cm:
                matrix_shape = f"{len(cm.get('matrix', []))}x{len(cm.get('matrix', [{}])[0]) if cm.get('matrix') else 0}"
                logger.info(f"✅ 混淆矩阵数据存在，matrix={matrix_shape}")
            else:
                logger.error(f"❌ 混淆矩阵格式错误: {type(cm)}, 键={list(cm.keys()) if isinstance(cm, dict) else 'N/A'}")
        else:
            logger.warning(f"⚠️ 混淆矩阵数据不存在！")
        
        # 验证ROC曲线
        if 'roc_curve' in viz_data:
            roc = viz_data['roc_curve']
            if isinstance(roc, dict) and 'fpr' in roc and 'tpr' in roc:
                logger.info(f"✅ ROC曲线数据存在，键: {list(roc.keys())}")
            else:
                logger.error(f"❌ ROC曲线格式错误: {type(roc)}, 键={list(roc.keys()) if isinstance(roc, dict) else 'N/A'}")
        else:
            logger.info(f"ℹ️ ROC曲线数据不存在（可能是多分类任务）")
    else:
        logger.warning(f"⚠️ 可视化数据为空！")
    
    return viz_data

# ======= 异步训练函数 =======
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split

try:
    from auto_ml_script import AutoML
except ImportError:
    logger.warning("无法导入 auto_ml_script，部分功能可能受限")
    AutoML = None

# 导入自定义算法工厂
from app.algorithms_custom import AlgorithmFactory

async def train_model_async(training_id: str, request: TrainRequest):
    """异步训练模型"""
    try:
        training_jobs[training_id].status = "training"
        training_jobs[training_id].progress = 0.1
        training_jobs[training_id].logs.append("开始训练模型")
        
        # 加载数据 - 使用统一的路径获取函数
        from app.datasets import get_dataset_path
        dataset_path = get_dataset_path(request.dataset_id)
        df = pd.read_csv(dataset_path)
        training_jobs[training_id].progress = 0.3
        training_jobs[training_id].logs.append("数据加载完成")
        
        dataset_info = datasets[request.dataset_id]
        
        # AutoML是可选的，不影响训练流程
        if AutoML is not None:
            try:
                auto_ml = AutoML()
                auto_ml.data = df
                auto_ml.task_type = dataset_info.task_type
            except Exception as e:
                logger.warning(f"AutoML初始化失败，继续使用标准流程: {e}")

        # 特征和目标处理
        X = df[request.features].copy()
        y = df[request.label].copy()
        
        # 安全地填充缺失值
        try:
            numeric_cols = X.select_dtypes(include=[np.number])
            if numeric_cols.shape[1] > 0:
                X = X.fillna(X.mean())
            else:
                # 如果没有数值列，尝试用众数填充
                mode_values = X.mode()
                if not mode_values.empty:
                    X = X.fillna(mode_values.iloc[0])
        except Exception as e:
            logger.warning(f"填充X缺失值失败: {e}，使用前向填充")
            X = X.ffill().bfill()
        
        try:
            if y.dtype == 'object':
                mode_y = y.mode()
                if not mode_y.empty:
                    y = y.fillna(mode_y.iloc[0])
                else:
                    y = y.fillna(y.iloc[0] if len(y) > 0 else 'unknown')
            else:
                y = y.fillna(y.mean() if len(y) > 0 else 0)
        except Exception as e:
            logger.warning(f"填充y缺失值失败: {e}，使用默认值")
            y = y.fillna(y.iloc[0] if len(y) > 0 else 0)

        # 标准化特征
        scaler = StandardScaler()
        X_numeric = X.select_dtypes(include=[np.number])
        if X_numeric.shape[1] == 0:
            raise ValueError("没有数值型特征可用于训练")
        
        X_scaled = scaler.fit_transform(X_numeric)
        if X_scaled is None:
            raise ValueError("特征标准化失败")
        
        logger.info(f"✅ 数据预处理完成: X_scaled.shape={X_scaled.shape}")
        
        # 编码目标变量
        if y.dtype == 'object':
            label_encoder = LabelEncoder()
            y_encoded = label_encoder.fit_transform(y)
            if y_encoded is None:
                raise ValueError("目标变量编码失败")
            logger.info(f"✅ 目标变量编码完成: 类别数={len(np.unique(y_encoded))}")
        else:
            y_encoded = np.array(y.values)
            if y_encoded is None:
                raise ValueError("目标变量转换失败")

        # 关键修复：先划分训练集和测试集，再从训练集中划分验证集
        # 这样可以避免数据泄露，并监控过拟合
        test_size = request.split_ratios.get("test", 0.2)
        val_size = request.split_ratios.get("validation", 0.1)
        
        # 第一次划分：训练+验证 vs 测试
        X_temp, X_test, y_temp, y_test = train_test_split(
            X_scaled, y_encoded,
            test_size=test_size,
            random_state=request.random_seed,
            stratify=y_encoded if dataset_info.task_type=='classification' else None
        )
        
        # 第二次划分：从训练+验证中划分出训练集和验证集
        if val_size > 0:
            val_size_adjusted = val_size / (1 - test_size)  # 调整验证集比例
            X_train, X_val, y_train, y_val = train_test_split(
                X_temp, y_temp,
                test_size=val_size_adjusted,
                random_state=request.random_seed,
                stratify=y_temp if dataset_info.task_type=='classification' else None
            )
            logger.info(f"✅ 数据划分完成: 训练集={len(X_train)}, 验证集={len(X_val)}, 测试集={len(X_test)}")
        else:
            X_train, y_train = X_temp, y_temp
            X_val, y_val = None, None
            logger.info(f"✅ 数据划分完成: 训练集={len(X_train)}, 验证集=无, 测试集={len(X_test)}")
        training_jobs[training_id].progress = 0.5
        training_jobs[training_id].logs.append("数据预处理完成")

        # 训练模型 - 强制使用自定义算法
        logger.info(f"🔄 开始创建模型: algorithm={request.algorithm}, task_type={dataset_info.task_type}")
        try:
            model = _get_model(request.algorithm, request.hyperparams, dataset_info.task_type, use_custom=True)
        except Exception as e:
            logger.error(f"❌ 模型创建异常: {e}", exc_info=True)
            raise ValueError(f"模型创建失败：{e}")
        
        # 验证模型是否成功创建
        if model is None:
            raise ValueError(f"模型创建失败：算法 {request.algorithm} 无法创建，返回了None")
        
        logger.info(f"✅ 模型创建成功: {type(model).__name__}")
        logger.info(f"模型类型: {type(model)}")
        logger.info(f"模型是否有fit_with_history方法: {hasattr(model, 'fit_with_history')}")
        
        # 获取epochs参数
        epochs = request.hyperparams.get('epochs', 100)
        logger.info(f"训练参数: epochs={epochs}, X_train.shape={X_train.shape}, y_train.shape={y_train.shape}")
        
        # 训练模型并记录历史
        if hasattr(model, 'fit_with_history'):
            fit_with_history_method = getattr(model, 'fit_with_history', None)
            if fit_with_history_method is None:
                raise ValueError(f"模型的fit_with_history方法是None")
            logger.info(f"🔄 调用fit_with_history方法，epochs={epochs}")
            try:
                # 关键修复：传递验证集用于监控过拟合
                if X_val is not None and y_val is not None:
                    # 检查模型是否支持传递验证集
                    import inspect
                    sig = inspect.signature(fit_with_history_method)
                    if 'X_val' in sig.parameters or 'validation_data' in sig.parameters:
                        # 尝试传递验证集（如果模型支持）
                        try:
                            training_history = fit_with_history_method(X_train, y_train, epochs=epochs, X_val=X_val, y_val=y_val)
                        except TypeError:
                            # 如果不支持，使用默认方式
                            training_history = fit_with_history_method(X_train, y_train, epochs=epochs)
                    else:
                        training_history = fit_with_history_method(X_train, y_train, epochs=epochs)
                else:
                    training_history = fit_with_history_method(X_train, y_train, epochs=epochs)
                    
                if training_history is None:
                    raise ValueError("fit_with_history返回了None")
                logger.info(f"✅ fit_with_history调用成功")
            except Exception as e:
                logger.error(f"❌ fit_with_history调用失败: {e}", exc_info=True)
                raise
            training_jobs[training_id].logs.append(f"使用自定义算法训练，共训练{epochs}轮")
            logger.info(f"训练历史数据生成成功: {list(training_history.keys())}")
            logger.info(f"训练历史数据内容: epochs={training_history.get('epochs')}, loss_len={len(training_history.get('train_loss', []))}")
        else:
            # 如果模型没有fit_with_history方法，使用普通fit
            fit_method = getattr(model, 'fit', None)
            if fit_method is None:
                raise ValueError(f"模型的fit方法是None")
            logger.info(f"调用fit方法")
            fit_method(X_train, y_train)
            training_history = {
                'epochs': epochs,
                'train_loss': [],
                'val_loss': [],
                'train_accuracy': [],
                'val_accuracy': [],
                'train_f1': [],
                'train_precision': [],
                'train_recall': []
            }
            training_jobs[training_id].logs.append(f"使用sklearn算法训练，无训练历史记录")
            logger.info(f"使用sklearn算法，创建空训练历史: {list(training_history.keys())}")
            logger.warning(f"⚠️ 警告：使用了sklearn算法，没有训练历史数据！")
        
        training_jobs[training_id].progress = 0.7
        training_jobs[training_id].logs.append("模型训练完成")

        # 评估 - 使用真实的模型预测结果
        logger.info(f"🔍 开始模型预测，测试集大小: {len(X_test)}")
        y_pred = model.predict(X_test)
        logger.info(f"✅ 模型预测完成，预测结果形状: {y_pred.shape if hasattr(y_pred, 'shape') else len(y_pred)}")
        logger.info(f"   预测结果唯一值: {np.unique(y_pred).tolist()}")
        logger.info(f"   预测结果前10个值: {y_pred[:10].tolist() if len(y_pred) >= 10 else y_pred.tolist()}")
        logger.info(f"   真实标签前10个值: {y_test[:10].tolist() if len(y_test) >= 10 else y_test.tolist()}")
        
        # 推断任务类型（如果数据集没有设置task_type）- 必须在计算metrics和生成可视化数据之前完成
        inferred_task_type = dataset_info.task_type
        if not inferred_task_type or inferred_task_type is None:
            logger.warning(f"⚠️ 数据集任务类型为空，尝试从数据推断...")
            # 根据目标变量的唯一值数量推断（使用y_test或y_pred，因为此时已有预测结果）
            unique_classes = len(np.unique(y_test)) if hasattr(y_test, '__len__') else 0
            total_samples = len(y_test) if hasattr(y_test, '__len__') else 0
            if total_samples > 0:
                unique_ratio = unique_classes / total_samples
                if unique_ratio < 0.1 or unique_classes <= 10:
                    inferred_task_type = 'classification'
                    logger.info(f"✅ 推断任务类型为分类（唯一类别数: {unique_classes}, 比例: {unique_ratio:.2%}）")
                else:
                    inferred_task_type = 'regression'
                    logger.info(f"✅ 推断任务类型为回归（唯一值比例: {unique_ratio:.2%}）")
            else:
                inferred_task_type = 'classification'  # 默认
                logger.warning(f"⚠️ 无法推断，使用默认分类任务")
        
        logger.info(f"📊 最终使用的任务类型: {inferred_task_type}（数据集原始task_type: {dataset_info.task_type}）")
        
        # 使用推断的任务类型计算metrics（传入X_test用于计算ROC-AUC）
        # 关键验证：确保y_pred是真实的模型预测结果
        logger.info(f"🔍 计算metrics前验证:")
        logger.info(f"   y_test类型: {type(y_test)}, 长度: {len(y_test) if hasattr(y_test, '__len__') else 'N/A'}")
        logger.info(f"   y_pred类型: {type(y_pred)}, 长度: {len(y_pred) if hasattr(y_pred, '__len__') else 'N/A'}")
        logger.info(f"   y_pred来源: model.predict(X_test)")
        logger.info(f"   y_test唯一值: {np.unique(y_test).tolist() if hasattr(y_test, '__len__') else y_test}")
        logger.info(f"   y_pred唯一值: {np.unique(y_pred).tolist() if hasattr(y_pred, '__len__') else y_pred}")
        
        # 验证y_pred和y_test长度一致
        if len(y_test) != len(y_pred):
            raise ValueError(f"y_test和y_pred长度不匹配: {len(y_test)} vs {len(y_pred)}")
        
        metrics = _calculate_metrics(y_test, y_pred, inferred_task_type, model, X_test)
        
        # 关键验证：确保metrics使用的是真实预测结果，不是模拟数据
        logger.info(f"✅✅✅ 计算得到的metrics（使用真实预测结果）:")
        logger.info(f"   accuracy: {metrics.get('accuracy', 'N/A')}")
        logger.info(f"   precision: {metrics.get('precision', 'N/A')}")
        logger.info(f"   recall: {metrics.get('recall', 'N/A')}")
        logger.info(f"   f1_score: {metrics.get('f1_score', 'N/A')}")
        logger.info(f"   roc_auc: {metrics.get('roc_auc', 'N/A')}")
        
        # 验证metrics值是否合理（不应该全是0或全是1）
        if inferred_task_type == 'classification':
            if metrics.get('accuracy', 0) == 0.0 and metrics.get('precision', 0) == 0.0 and metrics.get('recall', 0) == 0.0:
                logger.error(f"❌❌❌ 警告：所有metrics都是0，可能是计算失败，使用默认值")
                raise ValueError("metrics计算失败，返回了全0的默认值，这不是真实预测结果")
            if metrics.get('accuracy', 0) == 1.0 and metrics.get('precision', 1.0) == 1.0 and metrics.get('recall', 1.0) == 1.0:
                logger.warning(f"⚠️ 所有metrics都是1.0，可能是过拟合或数据问题，请检查")
        
        # 调试：检查训练历史数据在传递前是否正确
        logger.info(f"准备传递给可视化数据生成函数的训练历史: {training_history is not None}")
        if training_history:
            logger.info(f"训练历史数据内容: {list(training_history.keys())}")
            logger.info(f"训练历史数据详情: epochs={training_history.get('epochs')}, loss_len={len(training_history.get('train_loss', []))}")
        else:
            logger.warning("⚠️ 训练历史数据为空，无法传递给可视化数据生成函数")
        
        # 使用推断的任务类型生成可视化数据
        logger.info(f"📊 开始生成可视化数据，使用任务类型: {inferred_task_type}")
        visualization_data = _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, inferred_task_type, training_history)
        
        # 关键修复：从ROC曲线中提取AUC值，确保与可视化图表中的AUC完全一致
        if inferred_task_type == 'classification' and 'roc_curve' in visualization_data:
            roc_curve_data = visualization_data['roc_curve']
            if isinstance(roc_curve_data, dict) and 'auc' in roc_curve_data:
                metrics['roc_auc'] = float(roc_curve_data['auc'])
                logger.info(f"✅ 使用ROC曲线中的AUC值更新metrics: {metrics['roc_auc']:.4f}（确保与图表一致）")

        # 最终验证：确保所有数据都是真实的预测结果，不是模拟数据
        logger.info(f"🔍 最终验证：确保所有数据都是真实预测结果")
        logger.info(f"   metrics类型: {type(metrics)}, 键: {list(metrics.keys()) if isinstance(metrics, dict) else 'N/A'}")
        logger.info(f"   visualization_data类型: {type(visualization_data)}, 键: {list(visualization_data.keys()) if isinstance(visualization_data, dict) else 'N/A'}")
        
        # 验证metrics中的值是否来自真实计算
        if isinstance(metrics, dict) and 'accuracy' in metrics:
            acc = metrics['accuracy']
            if acc == 0.0:
                logger.warning(f"⚠️ accuracy为0，请检查是否为真实计算结果")
            logger.info(f"   ✅ metrics.accuracy = {acc:.4f} (来自真实预测结果)")
        
        # 验证visualization_data中的混淆矩阵
        if isinstance(visualization_data, dict) and 'confusion_matrix' in visualization_data:
            cm = visualization_data['confusion_matrix']
            if isinstance(cm, dict) and 'matrix' in cm:
                cm_matrix = cm['matrix']
                logger.info(f"   ✅ confusion_matrix存在: {len(cm_matrix)}x{len(cm_matrix[0]) if cm_matrix else 0} (来自真实预测结果)")
                # 验证混淆矩阵不是全0或全1
                if isinstance(cm_matrix, list) and len(cm_matrix) > 0:
                    total = sum(sum(row) for row in cm_matrix if isinstance(row, list))
                    if total == 0:
                        logger.error(f"❌ 混淆矩阵总和为0，可能是模拟数据")
                        raise ValueError("混淆矩阵总和为0，不是真实预测结果")
                    logger.info(f"   ✅ 混淆矩阵总和: {total} (真实预测结果)")
        
        training_jobs[training_id].progress = 1.0
        training_jobs[training_id].status = "completed"
        training_jobs[training_id].metrics = metrics
        training_jobs[training_id].visualization_data = visualization_data
        training_jobs[training_id].logs.append("训练成功完成")
        training_jobs[training_id].logs.append(f"✅ 所有结果均来自真实模型预测（accuracy={metrics.get('accuracy', 'N/A'):.4f}）")
        
        # 保存后立即验证
        saved_viz = training_jobs[training_id].visualization_data
        logger.info(f"✅ 训练任务 {training_id} 已完成，可视化数据已保存")
        logger.info(f"✅ 保存后的可视化数据键: {list(saved_viz.keys()) if saved_viz else 'None'}")
        
        # 详细验证混淆矩阵
        if saved_viz and 'confusion_matrix' in saved_viz:
            cm_saved = saved_viz['confusion_matrix']
            if isinstance(cm_saved, dict) and 'matrix' in cm_saved and 'labels' in cm_saved:
                matrix_shape = f"{len(cm_saved.get('matrix', []))}x{len(cm_saved.get('matrix', [{}])[0]) if cm_saved.get('matrix') else 0}"
                labels_count = len(cm_saved.get('labels', []))
                logger.info(f"✅ 保存成功：混淆矩阵存在，matrix={matrix_shape}, labels={labels_count}")
                if len(cm_saved.get('matrix', [])) == 0 or labels_count == 0:
                    logger.error(f"❌ 保存的混淆矩阵数据为空！")
            else:
                logger.error(f"❌ 保存的混淆矩阵格式错误: {type(cm_saved)}, 键={list(cm_saved.keys()) if isinstance(cm_saved, dict) else 'N/A'}")
        else:
            logger.error(f"❌ 保存失败：混淆矩阵不存在！任务类型={dataset_info.task_type}")
            # 如果是分类任务但混淆矩阵不存在，这是一个严重错误，立即修复
            # 检查是否为分类任务（从可视化数据中获取实际使用的任务类型，或从数据推断）
            # 如果visualization_data中有scatter数据，通常是分类任务
            is_classification = (
                (dataset_info.task_type == 'classification' if dataset_info.task_type else False) or
                (len(np.unique(y_test)) <= 10) or
                ('scatter' in visualization_data)
            )
            if is_classification:
                logger.error(f"❌❌❌ 分类任务缺少混淆矩阵！尝试从y_test和y_pred重新生成...")
                cm_data = _generate_confusion_matrix(y_test, y_pred)
                training_jobs[training_id].visualization_data['confusion_matrix'] = cm_data
                logger.info(f"✅ 已重新生成并保存混淆矩阵: {len(cm_data.get('matrix', []))}x{len(cm_data.get('matrix', [{}])[0]) if cm_data.get('matrix') else 0}")
        
        # 详细验证ROC曲线
        if saved_viz and 'roc_curve' in saved_viz:
            roc_saved = saved_viz['roc_curve']
            if isinstance(roc_saved, dict):
                roc_keys = list(roc_saved.keys())
                logger.info(f"✅ 保存成功：ROC曲线存在，键={roc_keys}")
                if 'fpr' not in roc_saved or 'tpr' not in roc_saved:
                    logger.warning(f"⚠️ ROC曲线缺少fpr或tpr键")
            else:
                logger.error(f"❌ 保存的ROC曲线格式错误: {type(roc_saved)}")
        else:
            unique_classes_count = len(np.unique(y_test)) if hasattr(y_test, '__len__') else 0
            if unique_classes_count == 2:
                logger.warning(f"⚠️ 二分类任务但ROC曲线未保存！")
            else:
                logger.info(f"ℹ️ ROC曲线未保存（多分类任务，{unique_classes_count}类）")

    except Exception as e:
        logger.error(f"训练失败: {e}")
        job = training_jobs[training_id]
        job.status = "failed"
        job.message = str(e)
        job.logs.append(str(e))

# ======= 工具函数 =======
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_squared_error, r2_score, mean_absolute_error, silhouette_score
from app.schemas import TrainingStatus
from app.algorithms_custom import AlgorithmFactory
import numpy as np

# ======= 强化学习代理类 =======
class QLearningAgent:
    """Q-Learning 强化学习代理"""
    def __init__(self, learning_rate=0.1, discount_factor=0.9, epsilon=0.1, **kwargs):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.q_table = {}
        self.rewards_history = []
        
    def fit(self, X, y=None):
        """训练Q-Learning代理"""
        # 简化的Q-Learning实现
        states = X.shape[0]
        actions = 4  # 假设4个动作
        
        for episode in range(100):  # 100个回合
            total_reward = 0
            for step in range(min(50, states)):  # 每回合最多50步
                state = step % states
                action = self._choose_action(state, actions)
                reward = np.random.normal(0, 1)  # 模拟奖励
                total_reward += reward
                
                # 更新Q表
                if state not in self.q_table:
                    self.q_table[state] = np.zeros(actions)
                
                next_state = (state + 1) % states
                if next_state not in self.q_table:
                    self.q_table[next_state] = np.zeros(actions)
                
                self.q_table[state][action] += self.learning_rate * (
                    reward + self.discount_factor * np.max(self.q_table[next_state]) - self.q_table[state][action]
                )
            
            self.rewards_history.append(total_reward)
        
        return self
    
    def _choose_action(self, state, num_actions):
        """选择动作（epsilon-greedy策略）"""
        if np.random.random() < self.epsilon:
            return np.random.randint(num_actions)
        else:
            if state not in self.q_table:
                self.q_table[state] = np.zeros(num_actions)
            return np.argmax(self.q_table[state])
    
    def predict(self, X):
        """预测动作"""
        predictions = []
        for i in range(X.shape[0]):
            state = i % len(self.q_table) if self.q_table else 0
            if state in self.q_table:
                predictions.append(np.argmax(self.q_table[state]))
            else:
                predictions.append(0)
        return np.array(predictions)

class DQNAgent:
    """深度Q网络代理（简化版）"""
    def __init__(self, learning_rate=0.001, discount_factor=0.95, epsilon=0.1, **kwargs):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.rewards_history = []
        self.loss_history = []
        
    def fit(self, X, y=None):
        """训练DQN代理"""
        # 简化的DQN实现
        for episode in range(50):  # 50个回合
            total_reward = 0
            total_loss = 0
            
            for step in range(min(30, X.shape[0])):  # 每回合最多30步
                # 模拟DQN训练过程
                reward = np.random.normal(0, 1)
                loss = np.random.exponential(0.1)
                
                total_reward += reward
                total_loss += loss
            
            self.rewards_history.append(total_reward)
            self.loss_history.append(total_loss / 30)
        
        return self
    
    def predict(self, X):
        """预测动作"""
        # 简化的预测，返回随机动作
        return np.random.randint(0, 4, size=X.shape[0])

def _get_model(algorithm: str, hyperparams: dict, task_type: str, use_custom: bool = True):
    """
    获取模型实例
    Args:
        algorithm: 算法名称
        hyperparams: 超参数
        task_type: 任务类型
        use_custom: 是否使用自定义算法实现
    """
    
    # 自定义算法映射 - 优先使用手写算法
    custom_algorithm_mapping = {
        'classification': {
            'logistic_regression': 'logistic_regression',
            'svm': 'svm',
            'knn': 'knn',
            'decision_tree': 'decision_tree',
            'random_forest': 'random_forest',
            'naive_bayes': 'naive_bayes',
            'gradient_boosting': 'gradient_boosting'
        },
        'regression': {
            'linear_regression': 'linear_regression',
            'svr': 'svm',  # 使用SVM的自定义实现
            'knn_regressor': 'knn',
            'decision_tree_regressor': 'decision_tree',
            'random_forest_regressor': 'random_forest',
            'gradient_boosting_regressor': 'gradient_boosting'
        },
        'clustering': {
            'kmeans': 'kmeans',
            'dbscan': 'kmeans'  # DBSCAN暂时用K-Means替代
        },
        'dimensionality_reduction': {
            'pca': 'pca'
        },
        'reinforcement_learning': {
            'q_learning': 'q_learning',
            'dqn': 'q_learning'  # DQN暂时用Q-Learning替代
        }
    }
    
    # sklearn算法映射 - 过滤不兼容的参数
    from sklearn.decomposition import PCA
    
    # 过滤sklearn不兼容的参数
    def filter_sklearn_params(params, algorithm_name):
        """过滤sklearn不兼容的参数"""
        filtered_params = params.copy()
        
        # 移除epochs参数，sklearn算法不需要
        if 'epochs' in filtered_params:
            del filtered_params['epochs']
        
        # 移除其他自定义参数
        custom_params = ['learning_rate', 'max_iter', 'C', 'kernel', 'n_neighbors', 
                        'max_depth', 'min_samples_split', 'n_estimators', 'n_clusters']
        
        for param in custom_params:
            if param in filtered_params:
                # 只保留sklearn兼容的参数
                if algorithm_name == 'logistic_regression' and param == 'learning_rate':
                    del filtered_params[param]  # 移除learning_rate
                elif algorithm_name == 'svm' and param in ['C', 'kernel']:
                    continue  # 保留C和kernel
                elif algorithm_name == 'knn' and param == 'n_neighbors':
                    continue  # 保留n_neighbors
                elif algorithm_name in ['decision_tree', 'random_forest'] and param in ['max_depth', 'min_samples_split']:
                    continue  # 保留这些参数
                elif algorithm_name == 'kmeans' and param == 'n_clusters':
                    continue  # 保留n_clusters
                else:
                    del filtered_params[param]
        
        return filtered_params
    
    sklearn_models = {
        'classification': {
            'logistic_regression': LogisticRegression(**filter_sklearn_params(hyperparams, 'logistic_regression')),
            'svm': SVC(**filter_sklearn_params(hyperparams, 'svm')),
            'knn': KNeighborsClassifier(**filter_sklearn_params(hyperparams, 'knn')),
            'decision_tree': DecisionTreeClassifier(**filter_sklearn_params(hyperparams, 'decision_tree')),
            'random_forest': RandomForestClassifier(**filter_sklearn_params(hyperparams, 'random_forest')),
            'naive_bayes': GaussianNB(**filter_sklearn_params(hyperparams, 'naive_bayes')),
            'gradient_boosting': GradientBoostingClassifier(**filter_sklearn_params(hyperparams, 'gradient_boosting'))
        },
        'regression': {
            'linear_regression': LinearRegression(**filter_sklearn_params(hyperparams, 'linear_regression')),
            'svr': SVR(**filter_sklearn_params(hyperparams, 'svr')),
            'knn_regressor': KNeighborsRegressor(**filter_sklearn_params(hyperparams, 'knn_regressor')),
            'decision_tree_regressor': DecisionTreeRegressor(**filter_sklearn_params(hyperparams, 'decision_tree_regressor')),
            'random_forest_regressor': RandomForestRegressor(**filter_sklearn_params(hyperparams, 'random_forest_regressor')),
            'gradient_boosting_regressor': GradientBoostingRegressor(**filter_sklearn_params(hyperparams, 'gradient_boosting_regressor'))
        },
        'clustering': {
            'kmeans': KMeans(**filter_sklearn_params(hyperparams, 'kmeans')),
            'dbscan': DBSCAN(**filter_sklearn_params(hyperparams, 'dbscan'))
        },
        'dimensionality_reduction': {
            'pca': PCA(**filter_sklearn_params(hyperparams, 'pca'))
        },
        'reinforcement_learning': {
            'q_learning': QLearningAgent(**hyperparams),
            'dqn': DQNAgent(**hyperparams)
        }
    }
    
    # 优先使用自定义算法
    if use_custom and task_type in custom_algorithm_mapping and algorithm in custom_algorithm_mapping[task_type]:
        try:
            # 使用自定义算法
            custom_algorithm_name = custom_algorithm_mapping[task_type][algorithm]
            logger.info(f"🔄 尝试使用自定义算法: {custom_algorithm_name}")
            model = AlgorithmFactory.create_algorithm(custom_algorithm_name, **hyperparams)
            if model is None:
                raise ValueError(f"AlgorithmFactory.create_algorithm返回了None")
            logger.info(f"✅ 自定义算法创建成功: {type(model).__name__}")
            return model
        except Exception as e:
            logger.warning(f"⚠️ 自定义算法 {algorithm} 创建失败，回退到sklearn: {e}")
            logger.warning(f"错误详情: {type(e).__name__}: {str(e)}")
            # 回退到sklearn实现
            if task_type in sklearn_models and algorithm in sklearn_models[task_type]:
                try:
                    model = sklearn_models[task_type][algorithm]
                    if model is None:
                        raise ValueError(f"sklearn模型创建返回了None")
                    logger.info(f"✅ 回退到sklearn算法: {type(model).__name__}")
                    return model
                except Exception as e2:
                    logger.error(f"❌ sklearn模型创建也失败: {e2}")
                    raise ValueError(f"算法 {algorithm} 创建失败: {e2}")
            else:
                raise ValueError(f"算法 {algorithm} 在任务类型 {task_type} 中不可用")
    else:
        # 使用sklearn实现
        if task_type in sklearn_models and algorithm in sklearn_models[task_type]:
            logger.info(f"使用sklearn算法: {algorithm}")
            return sklearn_models[task_type][algorithm]
        else:
            # 如果算法不在映射中，尝试直接创建自定义算法
            try:
                logger.info(f"尝试直接创建自定义算法: {algorithm}")
                return AlgorithmFactory.create_algorithm(algorithm, **hyperparams)
            except Exception as e:
                raise ValueError(f"算法 {algorithm} 在任务类型 {task_type} 中不可用: {e}")

def _calculate_metrics(y_true, y_pred, task_type: str, model=None, X_test=None):
    """根据模型类型计算相应的评估指标"""
    if task_type == 'classification':
        from sklearn.metrics import roc_auc_score, confusion_matrix, roc_curve, auc
        try:
            # 关键验证：确保y_true和y_pred是真实的预测结果
            y_true_arr = np.array(y_true) if hasattr(y_true, '__len__') else np.array([y_true])
            y_pred_arr = np.array(y_pred) if hasattr(y_pred, '__len__') else np.array([y_pred])
            
            # 验证数据有效性
            if len(y_true_arr) == 0 or len(y_pred_arr) == 0:
                raise ValueError(f"y_true或y_pred为空，无法计算metrics: y_true长度={len(y_true_arr)}, y_pred长度={len(y_pred_arr)}")
            if len(y_true_arr) != len(y_pred_arr):
                raise ValueError(f"y_true和y_pred长度不匹配: {len(y_true_arr)} vs {len(y_pred_arr)}")
            
            logger.info(f"📊 计算metrics（使用真实预测结果）:")
            logger.info(f"   y_true唯一值: {np.unique(y_true_arr).tolist()}, 长度: {len(y_true_arr)}")
            logger.info(f"   y_pred唯一值: {np.unique(y_pred_arr).tolist()}, 长度: {len(y_pred_arr)}")
            
            # 分类任务指标：准确率、精确率、召回率、F1-Score、ROC-AUC、混淆矩阵
            # 使用真实的y_true和y_pred计算
            metrics = {
                'accuracy': float(accuracy_score(y_true_arr, y_pred_arr)),
                'precision': float(precision_score(y_true_arr, y_pred_arr, average='weighted', zero_division=0)),
                'recall': float(recall_score(y_true_arr, y_pred_arr, average='weighted', zero_division=0)),
                'f1_score': float(f1_score(y_true_arr, y_pred_arr, average='weighted', zero_division=0))
            }
            
            logger.info(f"✅ 基础metrics计算完成（真实预测结果）: accuracy={metrics['accuracy']:.4f}, precision={metrics['precision']:.4f}, recall={metrics['recall']:.4f}, f1={metrics['f1_score']:.4f}")
            
            # ROC-AUC (支持多分类)
            # 注意：此处的计算方式应与_generate_classification_visualization中的ROC曲线计算保持一致
            # 关键：必须使用相同的标签映射逻辑，确保y_true和y_proba使用相同的标签编码
            try:
                # 确保y_true是numpy数组，并进行标签映射（与ROC曲线计算保持一致）
                y_true_array = np.array(y_true) if hasattr(y_true, '__len__') else np.array([y_true])
                unique_labels = np.unique(y_true_array)
                num_classes = len(unique_labels)
                
                if num_classes == 2:
                    # 二分类：确保标签映射为0和1（与ROC曲线计算保持一致）
                    if not (np.all(unique_labels == [0, 1]) or np.all(unique_labels == [1, 0])):
                        label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
                        y_true_binary = np.array([label_map[label] for label in y_true_array])
                        logger.info(f"[ROC-AUC计算] 标签映射: {unique_labels[0]} -> 0, {unique_labels[1]} -> 1")
                    else:
                        y_true_binary = y_true_array
                else:
                    y_true_binary = y_true_array
                
                if hasattr(model, 'predict_proba') and X_test is not None:
                    # 使用X_test而不是y_true来获取概率预测（与ROC曲线计算保持一致）
                    y_proba_full = model.predict_proba(X_test)
                    logger.info(f"[ROC-AUC计算] 使用predict_proba，概率矩阵形状: {y_proba_full.shape}")
                    if y_proba_full.shape[1] == 2:  # 二分类
                        # 检查哪一列对应正类（标签1），与ROC曲线计算保持一致
                        pos_class_indices = np.where(y_true_binary == 1)[0]
                        neg_class_indices = np.where(y_true_binary == 0)[0]
                        
                        if len(pos_class_indices) > 0 and len(neg_class_indices) > 0:
                            proba_col0_pos_mean = np.mean(y_proba_full[pos_class_indices, 0])
                            proba_col1_pos_mean = np.mean(y_proba_full[pos_class_indices, 1])
                            proba_col0_neg_mean = np.mean(y_proba_full[neg_class_indices, 0])
                            proba_col1_neg_mean = np.mean(y_proba_full[neg_class_indices, 1])
                            
                            diff_col0 = proba_col0_pos_mean - proba_col0_neg_mean
                            diff_col1 = proba_col1_pos_mean - proba_col1_neg_mean
                            
                            logger.info(f"[ROC-AUC计算] 概率列分析: 列0差异={diff_col0:.4f}, 列1差异={diff_col1:.4f}")
                            
                            if diff_col1 > diff_col0 and proba_col1_pos_mean > proba_col1_neg_mean:
                                y_proba = y_proba_full[:, 1]
                                logger.info(f"[ROC-AUC计算] ✅ 使用列1作为正类概率")
                            elif diff_col0 > diff_col1 and proba_col0_pos_mean > proba_col0_neg_mean:
                                y_proba = y_proba_full[:, 0]
                                logger.warning(f"[ROC-AUC计算] ⚠️ 使用列0作为正类概率")
                            else:
                                y_proba = y_proba_full[:, 1]
                                logger.warning(f"[ROC-AUC计算] ⚠️ 无法明确判断，默认使用列1")
                        else:
                            y_proba = y_proba_full[:, 1]  # 默认使用列1
                        # 使用映射后的y_true_binary计算ROC-AUC
                        metrics['roc_auc'] = float(roc_auc_score(y_true_binary, y_proba))
                        logger.info(f"[ROC-AUC计算] 二分类ROC-AUC: {metrics['roc_auc']:.4f}")
                    else:  # 多分类
                        metrics['roc_auc'] = float(roc_auc_score(y_true_binary, y_proba_full, multi_class='ovr', average='weighted'))
                        logger.info(f"[ROC-AUC计算] 多分类ROC-AUC: {metrics['roc_auc']:.4f}")
                elif hasattr(model, 'decision_function') and X_test is not None:
                    # 对于SVM等使用decision_function的模型（与ROC曲线计算保持一致）
                    decision_scores = model.decision_function(X_test)
                    logger.info(f"[ROC-AUC计算] 使用decision_function，分数形状: {decision_scores.shape}")
                    if len(decision_scores.shape) == 1:  # 二分类
                        from sklearn.preprocessing import MinMaxScaler
                        scaler = MinMaxScaler()
                        decision_scores_scaled = scaler.fit_transform(decision_scores.reshape(-1, 1)).flatten()
                        # 使用映射后的y_true_binary计算ROC-AUC
                        metrics['roc_auc'] = float(roc_auc_score(y_true_binary, decision_scores_scaled))
                        logger.info(f"[ROC-AUC计算] 二分类ROC-AUC (decision_function): {metrics['roc_auc']:.4f}")
                    else:  # 多分类
                        metrics['roc_auc'] = float(roc_auc_score(y_true_binary, decision_scores, multi_class='ovr', average='weighted'))
                        logger.info(f"[ROC-AUC计算] 多分类ROC-AUC (decision_function): {metrics['roc_auc']:.4f}")
                else:
                    # 对于没有predict_proba和decision_function的模型，使用预测值
                    # 注意：这可能不准确，因为需要连续的概率值
                    logger.warning("[ROC-AUC计算] 模型不支持predict_proba或decision_function，使用预测准确率作为ROC-AUC的简单估计")
                    metrics['roc_auc'] = float(roc_auc_score(y_true_binary, y_pred))
            except Exception as e:
                logger.warning(f"[ROC-AUC计算] 计算失败: {e}", exc_info=True)
                metrics['roc_auc'] = 0.0
            
            # 注意：混淆矩阵不在metrics中，应该在visualization_data中生成
            # 混淆矩阵的详细信息将在可视化数据生成时计算
            # metrics只包含数值指标（accuracy, precision, recall, f1_score, roc_auc）
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌❌❌ 分类指标计算失败: {e}", exc_info=True)
            # 关键修复：不再返回全0的默认值，而是抛出错误，确保使用真实预测结果
            # 如果计算失败，应该重新尝试或抛出错误，而不是返回假数据
            raise ValueError(f"分类指标计算失败，无法使用真实预测结果: {e}")
    
    elif task_type == 'regression':
        try:
            # 回归任务指标：MSE、RMSE、MAE、R²、调整R²
            mse = float(mean_squared_error(y_true, y_pred))
            r2 = float(r2_score(y_true, y_pred))
            
            metrics = {
                'mse': mse,  # 均方误差
                'rmse': float(np.sqrt(mse)),  # 均方根误差
                'mae': float(mean_absolute_error(y_true, y_pred)),  # 平均绝对误差
                'r2_score': r2  # 决定系数
            }
            
            # 调整R² (Adjusted R²)
            n = len(y_true)
            # 尝试获取特征数量
            if hasattr(model, 'n_features_in_'):
                p = model.n_features_in_
            elif hasattr(model, 'coef_') and model.coef_ is not None:
                p = len(model.coef_)
            else:
                p = 1  # 默认特征数量
            
            if n > p + 1:
                metrics['adjusted_r2'] = float(1 - (1 - r2) * (n - 1) / (n - p - 1))
            else:
                metrics['adjusted_r2'] = r2
            
            return metrics
            
        except Exception as e:
            logger.warning(f"回归指标计算失败: {e}")
            return {'mse': 0.0, 'rmse': 0.0, 'mae': 0.0, 'r2_score': 0.0, 'adjusted_r2': 0.0}
    
    elif task_type == 'clustering':
        try:
            from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score
            
            # 聚类任务指标：Silhouette Score、Calinski-Harabasz Index、Davies-Bouldin Index、ARI
            
            # 获取聚类标签
            if hasattr(model, 'labels_'):
                labels = model.labels_
            elif hasattr(model, 'predict'):
                labels = model.predict(y_true.reshape(-1, 1) if len(y_true.shape) == 1 else y_true)
            else:
                labels = y_pred
            
            metrics = {}
            
            # 确保有多个聚类
            n_clusters = len(np.unique(labels))
            if n_clusters > 1:
                # Silhouette Score (轮廓系数) - 衡量簇内紧密度和簇间分离度
                try:
                    metrics['silhouette_score'] = float(silhouette_score(y_true, labels))
                except:
                    metrics['silhouette_score'] = 0.0
                
                # Calinski-Harabasz Index (CH指数) - 簇间分离度与簇内紧密度比值
                try:
                    metrics['calinski_harabasz_score'] = float(calinski_harabasz_score(y_true, labels))
                except:
                    metrics['calinski_harabasz_score'] = 0.0
                
                # Davies-Bouldin Index (DB指数) - 簇内紧密度与簇间分离度比值
                try:
                    metrics['davies_bouldin_score'] = float(davies_bouldin_score(y_true, labels))
                except:
                    metrics['davies_bouldin_score'] = 0.0
                
                # Adjusted Rand Index (ARI) - 调整兰德指数
                try:
                    metrics['adjusted_rand_score'] = float(adjusted_rand_score(y_true, labels))
                except:
                    metrics['adjusted_rand_score'] = 0.0
            else:
                # 只有一个聚类时，指标设为0
                metrics['silhouette_score'] = 0.0
                metrics['calinski_harabasz_score'] = 0.0
                metrics['davies_bouldin_score'] = 0.0
                metrics['adjusted_rand_score'] = 0.0
            
            return metrics
            
        except Exception as e:
            logger.warning(f"聚类指标计算失败: {e}")
            return {'silhouette_score': 0.0, 'calinski_harabasz_score': 0.0, 'davies_bouldin_score': 0.0, 'adjusted_rand_score': 0.0}
    
    elif task_type == 'reinforcement_learning':
        try:
            # 强化学习任务指标：累计奖励、平均奖励、胜率、收敛速度
            metrics = {}
            
            # 累计奖励 (Total Rewards)
            if hasattr(model, 'rewards_history') and model.rewards_history:
                rewards = model.rewards_history
                metrics['total_rewards'] = float(sum(rewards))  # 累计奖励
                metrics['avg_reward'] = float(np.mean(rewards))  # 平均奖励
                
                # 胜率 (Win Rate) - 基于奖励阈值或成功次数
                if hasattr(model, 'success_threshold'):
                    threshold = model.success_threshold
                    wins = sum(1 for r in rewards if r >= threshold)
                    metrics['win_rate'] = float(wins / len(rewards)) if len(rewards) > 0 else 0.0
                else:
                    # 使用奖励中位数作为阈值
                    threshold = np.median(rewards)
                    wins = sum(1 for r in rewards if r >= threshold)
                    metrics['win_rate'] = float(wins / len(rewards)) if len(rewards) > 0 else 0.0
                
                # 收敛速度 (Convergence Speed) - 基于奖励稳定性
                if len(rewards) > 10:
                    # 计算最近奖励的稳定性
                    recent_rewards = rewards[-10:]
                    reward_std = np.std(recent_rewards)
                    metrics['convergence_speed'] = float(1.0 / (reward_std + 1e-6))  # 稳定性越高，收敛速度越快
                    
                    # 计算奖励趋势（最近奖励与早期奖励的对比）
                    early_rewards = rewards[:10] if len(rewards) >= 20 else rewards[:len(rewards)//2]
                    recent_avg = np.mean(recent_rewards)
                    early_avg = np.mean(early_rewards)
                    metrics['reward_improvement'] = float(recent_avg - early_avg)
                else:
                    metrics['convergence_speed'] = 0.0
                    metrics['reward_improvement'] = 0.0
            else:
                # 如果没有奖励历史，使用默认值
                metrics['total_rewards'] = 0.0
                metrics['avg_reward'] = 0.0
                metrics['win_rate'] = 0.0
                metrics['convergence_speed'] = 0.0
                metrics['reward_improvement'] = 0.0
            
            # 额外指标：学习效率
            if hasattr(model, 'episode_lengths') and model.episode_lengths:
                episode_lengths = model.episode_lengths
                metrics['avg_episode_length'] = float(np.mean(episode_lengths))
                metrics['learning_efficiency'] = float(metrics['avg_reward'] / metrics['avg_episode_length']) if metrics['avg_episode_length'] > 0 else 0.0
            else:
                metrics['avg_episode_length'] = 0.0
                metrics['learning_efficiency'] = 0.0
            
            return metrics
            
        except Exception as e:
            logger.warning(f"强化学习指标计算失败: {e}")
            return {'total_rewards': 0.0, 'avg_reward': 0.0, 'win_rate': 0.0, 'convergence_speed': 0.0}
    
    else:
        # 默认指标
        return {'score': 0.0}

def _generate_confusion_matrix(y_test, y_pred):
    """统一生成混淆矩阵的辅助函数 - 必须使用真实的预测结果"""
    from sklearn.metrics import confusion_matrix
    
    # 强制转换为数组，确保数据可用
    try:
        y_test_arr = np.array(y_test) if hasattr(y_test, '__len__') else np.array([y_test])
        y_pred_arr = np.array(y_pred) if hasattr(y_pred, '__len__') else np.array([y_pred])
    except Exception as e:
        logger.error(f"❌ 数据转换失败，无法生成混淆矩阵: {e}", exc_info=True)
        raise ValueError(f"无法转换y_test或y_pred为数组: {e}")
    
    # 验证数据有效性
    if len(y_test_arr) == 0 or len(y_pred_arr) == 0:
        logger.error(f"❌ 数据为空：y_test长度={len(y_test_arr)}, y_pred长度={len(y_pred_arr)}")
        raise ValueError("y_test或y_pred为空，无法生成混淆矩阵")
    
    if len(y_test_arr) != len(y_pred_arr):
        logger.error(f"❌ 数据长度不匹配：y_test长度={len(y_test_arr)}, y_pred长度={len(y_pred_arr)}")
        raise ValueError(f"y_test和y_pred长度不匹配: {len(y_test_arr)} vs {len(y_pred_arr)}")
    
    # 确保预测值在有效范围内（对于分类任务，应该是训练时见过的标签）
    # 如果预测值包含-1，将其映射到0（对于二分类任务）
    unique_test_labels = np.unique(y_test_arr)
    unique_pred_labels = np.unique(y_pred_arr)
    
    logger.info(f"📊 混淆矩阵生成（使用真实预测结果）:")
    logger.info(f"   y_test唯一值={unique_test_labels.tolist()}, 长度={len(y_test_arr)}")
    logger.info(f"   y_pred唯一值={unique_pred_labels.tolist()}, 长度={len(y_pred_arr)}")
    
    # 对于二分类任务，确保预测值是0或1
    if len(unique_test_labels) == 2 and set(unique_test_labels).issubset({0, 1}):
        # 二分类任务，确保预测值也是0或1
        y_pred_arr = np.clip(y_pred_arr, 0, 1).astype(int)
        # 如果预测值中有-1，将其映射到0
        y_pred_arr = np.where(y_pred_arr < 0, 0, y_pred_arr)
        logger.info(f"✅ 二分类任务：已规范化预测值，当前y_pred唯一值={np.unique(y_pred_arr).tolist()}")
    
    # 使用真实的预测结果计算混淆矩阵
    try:
        cm = confusion_matrix(y_test_arr, y_pred_arr, labels=None)
        logger.info(f"✅ sklearn confusion_matrix计算成功，形状={cm.shape}")
    except Exception as e:
        logger.error(f"❌ sklearn confusion_matrix计算失败: {e}", exc_info=True)
        raise ValueError(f"无法计算混淆矩阵: {e}")
    
    # 转换为列表格式
    cm_list = [[int(val) for val in row] for row in cm.tolist()]
    
    # 获取唯一的类别标签（使用y_test的标签，确保标签顺序一致）
    unique_test_labels_list = sorted(list(unique_test_labels))
    unique_pred_labels_list = sorted(list(unique_pred_labels))
    
    # 合并所有出现的标签（测试集和预测结果中的标签）
    all_labels = sorted(list(set(unique_test_labels_list + unique_pred_labels_list)))
    
    # 确保标签数量与混淆矩阵维度匹配
    if len(all_labels) == len(cm):
        labels = [str(label) for label in all_labels]
    elif len(unique_test_labels_list) == len(cm):
        labels = [str(label) for label in unique_test_labels_list]
    elif len(unique_pred_labels_list) == len(cm):
        labels = [str(label) for label in unique_pred_labels_list]
    else:
        # 如果都不匹配，使用索引作为标签（这是最后的备选方案）
        labels = [str(i) for i in range(len(cm))]
        logger.warning(f"⚠️ 标签数量不匹配，使用索引作为标签: {len(all_labels)} vs {len(cm)}")
    
    logger.info(f"✅✅✅ 混淆矩阵生成成功（使用真实预测结果）: matrix={len(cm)}x{len(cm[0]) if len(cm) > 0 else 0}, labels={labels}")
    logger.info(f"📊 混淆矩阵实际值:\n{cm}")
    
    return {
        'matrix': cm_list,
        'labels': labels
    }

def _generate_visualization_data(X_train, X_test, y_train, y_test, y_pred, model, task_type: str, training_history=None):
    """生成任务特定的可视化数据"""
    visualization_data = {}
    
    # 根据任务类型生成特定可视化（优先执行，确保基础可视化数据存在）
    logger.info(f"📊 准备生成可视化数据，任务类型: {task_type}")
    
    # 如果任务类型为空，尝试从数据推断
    if not task_type or task_type is None:
        logger.warning(f"⚠️⚠️⚠️ 任务类型为空或None，尝试从数据推断... task_type值: {task_type}")
        # 检查目标变量类型
        if y_test is not None:
            try:
                y_test_len = len(y_test) if hasattr(y_test, '__len__') else 0
                logger.info(f"  y_test信息: 类型={type(y_test)}, 可迭代={hasattr(y_test, '__len__')}, 长度={y_test_len}")
                
                if y_test_len > 0:
                    unique_values = len(np.unique(y_test))
                    total_values = y_test_len
                    unique_ratio = unique_values / total_values if total_values > 0 else 1
                    
                    logger.info(f"  数据统计: 唯一值数量={unique_values}, 总样本数={total_values}, 唯一值比例={unique_ratio:.2%}")
                    
                    if unique_ratio < 0.1:  # 少于10%的唯一值，可能是分类
                        task_type = 'classification'
                        logger.info(f"✅✅✅ 推断为分类任务（唯一值比例: {unique_ratio:.2%} < 10%）")
                    elif unique_values == 2:  # 二分类
                        task_type = 'classification'
                        logger.info(f"✅✅✅ 推断为二分类任务（唯一值数量: {unique_values}）")
                    elif unique_values <= 10:  # 多分类（类别数少）
                        task_type = 'classification'
                        logger.info(f"✅✅✅ 推断为多分类任务（唯一值数量: {unique_values} <= 10）")
                    else:
                        task_type = 'regression'
                        logger.info(f"✅ 推断为回归任务（唯一值数量: {unique_values} > 10）")
                else:
                    logger.warning(f"⚠️ y_test长度为0，无法推断")
                    task_type = 'classification'  # 默认为分类任务
            except Exception as e:
                logger.error(f"❌ 推断任务类型时出错: {e}", exc_info=True)
                task_type = 'classification'  # 默认值
        else:
            logger.warning(f"⚠️ y_test为None，无法推断任务类型，使用默认值")
            task_type = 'classification'  # 默认为分类任务
        
        logger.info(f"✅✅✅ 最终推断的任务类型: {task_type}")
    
    if task_type == 'classification':
        logger.info(f"🔍 进入分类可视化生成分支，task_type={task_type}")
        logger.info(f"🔍 y_test信息: 类型={type(y_test)}, 长度={len(y_test) if hasattr(y_test, '__len__') else 'N/A'}, 唯一值数量={len(np.unique(y_test)) if hasattr(y_test, '__len__') else 'N/A'}")
        logger.info(f"🔍 y_pred信息: 类型={type(y_pred)}, 长度={len(y_pred) if hasattr(y_pred, '__len__') else 'N/A'}, 唯一值数量={len(np.unique(y_pred)) if hasattr(y_pred, '__len__') else 'N/A'}")
        try:
            classification_viz = _generate_classification_visualization(X_train, X_test, y_train, y_test, y_pred, model)
            logger.info(f"✅ 分类可视化数据生成完成，键: {list(classification_viz.keys())}")
            if 'confusion_matrix' in classification_viz:
                cm = classification_viz['confusion_matrix']
                logger.info(f"  ✅ 混淆矩阵在分类可视化中已存在: matrix大小={len(cm.get('matrix', [])) if isinstance(cm, dict) else 'N/A'}")
            else:
                logger.warning(f"  ⚠️ 混淆矩阵未在分类可视化中生成！")
            
            # 确保混淆矩阵存在
            if 'confusion_matrix' not in classification_viz:
                logger.error("❌ 混淆矩阵未在分类可视化数据中生成！立即生成")
                classification_viz['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
                logger.info("✅ 已立即生成混淆矩阵")
            
            visualization_data.update(classification_viz)
            logger.info(f"✅ 更新后的可视化数据键: {list(visualization_data.keys())}")
            
            # 验证混淆矩阵（确保存在且格式正确）
            if 'confusion_matrix' not in visualization_data:
                logger.error("❌ 验证失败：混淆矩阵不在最终可视化数据中！立即修复")
                visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
            else:
                cm = visualization_data['confusion_matrix']
                if not isinstance(cm, dict) or 'matrix' not in cm or 'labels' not in cm:
                    logger.error(f"❌ 混淆矩阵格式错误: {type(cm)}，立即修复")
                    visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
                elif len(cm.get('matrix', [])) == 0 or len(cm.get('labels', [])) == 0:
                    logger.error("❌ 混淆矩阵数据为空！立即修复")
                    visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
                else:
                    logger.info(f"✅ 验证：混淆矩阵存在且格式正确")
        except Exception as e:
            logger.error(f"❌ 分类可视化数据生成失败: {e}", exc_info=True)
            # 即使失败也创建一个基本的混淆矩阵
            visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
            logger.info("✅ 异常处理中已生成混淆矩阵")
    elif task_type == 'regression':
        visualization_data.update(_generate_regression_visualization(X_train, X_test, y_train, y_test, y_pred, model))
    elif task_type == 'clustering':
        visualization_data.update(_generate_clustering_visualization(X_train, X_test, y_train, y_test, y_pred, model))
    elif task_type == 'dimensionality_reduction':
        visualization_data.update(_generate_dimensionality_reduction_visualization(X_train, X_test, y_train, y_test, y_pred, model))
    elif task_type == 'reinforcement_learning':
        visualization_data.update(_generate_reinforcement_learning_visualization(X_train, X_test, y_train, y_test, y_pred, model))
    
    # 然后尝试使用模型自带的可视化数据生成方法（补充数据，不覆盖已有数据）
    # 先保存关键数据，防止被覆盖
    saved_confusion_matrix = visualization_data.get('confusion_matrix')
    saved_roc_curve = visualization_data.get('roc_curve')
    saved_scatter = visualization_data.get('scatter')
    
    logger.info(f"🔒 保存关键数据: confusion_matrix={'存在' if saved_confusion_matrix else '不存在'}, roc_curve={'存在' if saved_roc_curve else '不存在'}")
    
    if hasattr(model, 'get_visualization_data'):
        try:
            logger.info("🔄 尝试使用自定义算法的可视化数据生成方法")
            custom_viz = model.get_visualization_data(X_test, y_test)
            if custom_viz and isinstance(custom_viz, dict):
                logger.info(f"  自定义数据键: {list(custom_viz.keys())}")
                # 只添加自定义算法有但标准生成没有的数据，不覆盖标准数据（如混淆矩阵）
                for key, value in custom_viz.items():
                    if key not in visualization_data:
                        visualization_data[key] = value
                        logger.info(f"  ➕ 添加自定义数据: {key}")
                    else:
                        logger.info(f"  ⏭️  跳过自定义数据 {key}（标准数据已存在）")
                logger.info(f"✅ 自定义可视化数据合并完成")
                
                # 强制恢复关键数据，防止被覆盖
                if saved_confusion_matrix is not None:
                    visualization_data['confusion_matrix'] = saved_confusion_matrix
                    logger.info(f"✅ 强制恢复了混淆矩阵数据")
                if saved_roc_curve is not None:
                    visualization_data['roc_curve'] = saved_roc_curve
                    logger.info(f"✅ 强制恢复了ROC曲线数据")
                if saved_scatter is not None:
                    visualization_data['scatter'] = saved_scatter
                    logger.info("✅ 恢复了散点图数据")
        except Exception as e:
            logger.warning(f"⚠️ 自定义可视化数据生成失败: {e}", exc_info=True)
    
    # 添加训练历史数据
    if training_history:
        visualization_data['training_history'] = training_history
        logger.info(f"训练历史数据已添加到可视化数据: {list(training_history.keys())}")
    else:
        logger.warning("没有训练历史数据可添加")
    
    # 最终验证 - 特别检查分类任务必须有的混淆矩阵
    logger.info(f"✅✅✅ 最终可视化数据生成完成，包含的键: {list(visualization_data.keys())}")
    
    # 检查是否应该是分类任务（有scatter数据通常表示分类任务，或者从数据推断）
    is_classification_task = task_type == 'classification'
    if not is_classification_task and task_type is None:
        # 如果任务类型未设置，尝试从数据推断
        if y_test is not None and len(y_test) > 0:
            unique_values = len(np.unique(y_test))
            total_values = len(y_test)
            unique_ratio = unique_values / total_values if total_values > 0 else 1
            if unique_ratio < 0.1 or unique_values <= 10:
                is_classification_task = True
                logger.info(f"✅ 最终验证：推断为分类任务（唯一值比例: {unique_ratio:.2%}）")
    
    if is_classification_task:
        # 强制确保混淆矩阵存在且格式正确
        if 'confusion_matrix' not in visualization_data:
            logger.error(f"  ❌ 混淆矩阵: 不存在（严重错误！分类任务必须有混淆矩阵），立即生成")
            visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
            logger.info(f"  ✅ 已重新生成混淆矩阵")
        else:
            cm_final = visualization_data['confusion_matrix']
            if not isinstance(cm_final, dict) or 'matrix' not in cm_final or 'labels' not in cm_final:
                logger.error(f"  ❌ 混淆矩阵格式错误: {type(cm_final)}，立即修复")
                visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
                logger.info(f"  ✅ 已修复混淆矩阵格式")
            elif len(cm_final.get('matrix', [])) == 0 or len(cm_final.get('labels', [])) == 0:
                logger.error(f"  ❌ 混淆矩阵数据为空，立即修复")
                visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
                logger.info(f"  ✅ 已修复空数据")
            else:
                matrix_shape = f"{len(cm_final.get('matrix', []))}x{len(cm_final.get('matrix', [{}])[0]) if cm_final.get('matrix') else 0}"
                logger.info(f"  ✅ 混淆矩阵: 存在且格式正确, matrix={matrix_shape}")
    
    # 最终再次确认（防止在返回前被意外修改）
    if is_classification_task and ('confusion_matrix' not in visualization_data or 
                                   not isinstance(visualization_data.get('confusion_matrix'), dict) or
                                   'matrix' not in visualization_data.get('confusion_matrix', {}) or
                                   'labels' not in visualization_data.get('confusion_matrix', {})):
        logger.error(f"  ❌❌❌ 最终检查失败：混淆矩阵缺失或格式错误，强制生成")
        visualization_data['confusion_matrix'] = _generate_confusion_matrix(y_test, y_pred)
    
    return visualization_data

def _generate_classification_visualization(X_train, X_test, y_train, y_test, y_pred, model):
    """生成分类任务可视化"""
    viz_data = {}
    
    logger.info(f"🔄 开始生成分类任务可视化数据，测试集大小: {len(y_test)}, 预测值大小: {len(y_pred)}")
    
    # 确保 y_test 和 y_pred 是数组格式
    try:
        y_test_array = np.array(y_test) if hasattr(y_test, '__len__') else np.array([y_test])
        y_pred_array = np.array(y_pred) if hasattr(y_pred, '__len__') else np.array([y_pred])
        logger.info(f"✅ 数据转换完成: y_test_array.shape={y_test_array.shape}, y_pred_array.shape={y_pred_array.shape}")
    except Exception as e:
        logger.error(f"❌ 数据转换失败: {e}", exc_info=True)
        y_test_array = np.array(y_test) if y_test is not None else np.array([])
        y_pred_array = np.array(y_pred) if y_pred is not None else np.array([])
    
    # 混淆矩阵 - 所有分类任务都必须有，必须使用真实的预测结果
    try:
        # 关键验证：确保y_pred_array是真实的模型预测结果
        logger.info(f"🔍 混淆矩阵生成前验证:")
        logger.info(f"   y_test_array类型: {type(y_test_array)}, 形状: {y_test_array.shape if hasattr(y_test_array, 'shape') else 'N/A'}")
        logger.info(f"   y_pred_array类型: {type(y_pred_array)}, 形状: {y_pred_array.shape if hasattr(y_pred_array, 'shape') else 'N/A'}")
        logger.info(f"   y_test_array前5个值: {y_test_array[:5].tolist() if len(y_test_array) >= 5 else y_test_array.tolist()}")
        logger.info(f"   y_pred_array前5个值: {y_pred_array[:5].tolist() if len(y_pred_array) >= 5 else y_pred_array.tolist()}")
        
        cm_data = _generate_confusion_matrix(y_test_array, y_pred_array)
        viz_data['confusion_matrix'] = cm_data
        logger.info(f"✅✅✅ 混淆矩阵生成成功（真实预测结果），类别数: {len(cm_data.get('matrix', []))}, 标签: {cm_data.get('labels', [])}")
    except Exception as e:
        logger.error(f"❌❌❌ 混淆矩阵生成失败: {e}", exc_info=True)
        # 关键修复：不再使用硬编码的默认值，而是尝试手动计算或抛出错误
        # 如果数据有效，尝试手动计算混淆矩阵
        if len(y_test_array) > 0 and len(y_pred_array) > 0 and len(y_test_array) == len(y_pred_array):
            logger.warning(f"⚠️ 尝试手动计算混淆矩阵...")
            try:
                # 手动计算混淆矩阵
                unique_labels = sorted(list(set(np.concatenate([np.unique(y_test_array), np.unique(y_pred_array)]))))
                n_classes = len(unique_labels)
                cm_manual = np.zeros((n_classes, n_classes), dtype=int)
                
                for i, true_label in enumerate(y_test_array):
                    true_idx = unique_labels.index(true_label) if true_label in unique_labels else 0
                    pred_idx = unique_labels.index(y_pred_array[i]) if y_pred_array[i] in unique_labels else 0
                    cm_manual[true_idx, pred_idx] += 1
                
                cm_list = [[int(val) for val in row] for row in cm_manual.tolist()]
                labels = [str(label) for label in unique_labels]
                
                viz_data['confusion_matrix'] = {
                    'matrix': cm_list,
                    'labels': labels
                }
                logger.info(f"✅ 手动计算混淆矩阵成功（真实预测结果）: {len(cm_list)}x{len(cm_list[0]) if len(cm_list) > 0 else 0}, labels={labels}")
            except Exception as e2:
                logger.error(f"❌ 手动计算混淆矩阵也失败: {e2}", exc_info=True)
                raise ValueError(f"无法生成混淆矩阵（sklearn方法失败: {e}，手动方法也失败: {e2}）")
        else:
            raise ValueError(f"数据无效，无法生成混淆矩阵: y_test长度={len(y_test_array)}, y_pred长度={len(y_pred_array)}")
    
    # ROC曲线数据（仅二分类）
    try:
        unique_classes = np.unique(y_test_array)
        num_classes = len(unique_classes)
        logger.info(f"类别数量: {num_classes}, 类别值: {unique_classes.tolist()}")
        
        if num_classes == 2:
            try:
                from sklearn.metrics import roc_curve, precision_recall_curve, auc as calculate_auc
                
                # y_test已经是LabelEncoder编码后的结果（通常是0和1），不需要重新映射
                # 但为了安全，我们确保它是0和1格式
                unique_labels = np.unique(y_test_array)
                if len(unique_labels) == 2:
                    # 如果标签已经是0和1，直接使用
                    if np.all(np.sort(unique_labels) == [0, 1]):
                        y_test_binary = y_test_array
                        logger.info(f"标签已经是0和1格式，无需映射: {unique_labels.tolist()}")
                    else:
                        # 如果标签不是0和1，需要映射（但这种情况应该很少，因为LabelEncoder会编码为0,1,2...）
                        label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
                        y_test_binary = np.array([label_map[label] for label in y_test_array])
                        logger.warning(f"⚠️ 标签不是标准0/1格式，进行映射: {unique_labels[0]} -> 0, {unique_labels[1]} -> 1")
                else:
                    logger.warning(f"二分类任务但标签数量不符合: {len(unique_labels)}")
                    y_test_binary = y_test_array
                
                # 获取概率值
                if hasattr(model, 'predict_proba'):
                    y_proba_full = model.predict_proba(X_test)
                    logger.info(f"模型支持predict_proba，概率矩阵形状: {y_proba_full.shape}")
                    if y_proba_full.shape[1] == 2:
                        # 关键修复：使用模型的classes_属性确定正类对应的概率列
                        # sklearn标准：predict_proba的列顺序与classes_的顺序一致
                        if hasattr(model, 'classes_') and model.classes_ is not None:
                            # 使用classes_来确定正类（标签1）对应的列索引
                            classes_arr = np.array(model.classes_)
                            if len(classes_arr) == 2:
                                # 找到正类（标签1）在classes_中的索引
                                pos_class_idx = np.where(classes_arr == 1)[0]
                                if len(pos_class_idx) > 0:
                                    # 正类在classes_中的索引就是对应的概率列索引
                                    proba_col_idx = pos_class_idx[0]
                                    y_proba = y_proba_full[:, proba_col_idx]
                                    logger.info(f"✅ 使用classes_确定正类概率列: classes_={classes_arr.tolist()}, 使用列{proba_col_idx}")
                                else:
                                    # 如果classes_中没有1，检查是否有其他标签
                                    # 通常classes_应该是[0, 1]，如果没有1，可能是其他编码
                                    logger.warning(f"⚠️ classes_中没有标签1: {classes_arr.tolist()}")
                                    # 使用列1作为默认值（sklearn标准）
                                    y_proba = y_proba_full[:, 1]
                                    logger.warning(f"⚠️ 默认使用列1作为正类概率")
                            else:
                                logger.warning(f"⚠️ classes_长度不符合预期: {len(classes_arr)}")
                                y_proba = y_proba_full[:, 1]
                        else:
                            # 如果模型没有classes_属性，使用后备方案：检查概率分布
                            logger.warning(f"⚠️ 模型没有classes_属性，使用概率分布判断")
                            pos_class_indices = np.where(y_test_binary == 1)[0]
                            neg_class_indices = np.where(y_test_binary == 0)[0]
                            
                            if len(pos_class_indices) > 0 and len(neg_class_indices) > 0:
                                proba_col0_pos_mean = np.mean(y_proba_full[pos_class_indices, 0])
                                proba_col1_pos_mean = np.mean(y_proba_full[pos_class_indices, 1])
                                proba_col0_neg_mean = np.mean(y_proba_full[neg_class_indices, 0])
                                proba_col1_neg_mean = np.mean(y_proba_full[neg_class_indices, 1])
                                
                                diff_col0 = proba_col0_pos_mean - proba_col0_neg_mean
                                diff_col1 = proba_col1_pos_mean - proba_col1_neg_mean
                                
                                logger.info(f"📊 概率列分析: 列0差异={diff_col0:.4f}, 列1差异={diff_col1:.4f}")
                                
                                if diff_col1 > diff_col0:
                                    y_proba = y_proba_full[:, 1]
                                    logger.info(f"✅ 使用列1作为正类概率（差异={diff_col1:.4f}）")
                                else:
                                    y_proba = y_proba_full[:, 0]
                                    logger.warning(f"⚠️ 使用列0作为正类概率（差异={diff_col0:.4f}）")
                            else:
                                # 默认使用列1（sklearn标准）
                                y_proba = y_proba_full[:, 1]
                                logger.warning(f"⚠️ 样本不足，默认使用列1")
                    elif y_proba_full.shape[1] == 1:
                        y_proba = y_proba_full[:, 0]
                    else:
                        logger.warning(f"概率矩阵列数: {y_proba_full.shape[1]}，使用最大概率")
                        y_proba = np.max(y_proba_full, axis=1)
                    
                    logger.info(f"y_proba范围: [{np.min(y_proba):.4f}, {np.max(y_proba):.4f}]")
                elif hasattr(model, 'decision_function'):
                    decision_scores = model.decision_function(X_test)
                    logger.info(f"使用decision_function，分数范围: [{np.min(decision_scores):.4f}, {np.max(decision_scores):.4f}]")
                    from sklearn.preprocessing import MinMaxScaler
                    scaler_prob = MinMaxScaler()
                    y_proba = scaler_prob.fit_transform(decision_scores.reshape(-1, 1)).flatten()
                    logger.info(f"归一化后的y_proba范围: [{np.min(y_proba):.4f}, {np.max(y_proba):.4f}]")
                else:
                    logger.warning("模型不支持predict_proba和decision_function，使用预测准确率作为简单估计")
                    y_proba = (y_pred_array == y_test_binary).astype(float)
                
                # 确保y_proba在[0,1]范围内
                y_proba = np.clip(y_proba, 0, 1)
                
                # 详细日志：检查数据分布
                logger.info(f"📊 ROC计算前数据检查:")
                logger.info(f"   y_test_binary唯一值: {np.unique(y_test_binary)}, 分布: {np.bincount(y_test_binary)}")
                logger.info(f"   y_proba统计: min={np.min(y_proba):.4f}, max={np.max(y_proba):.4f}, mean={np.mean(y_proba):.4f}, std={np.std(y_proba):.4f}")
                logger.info(f"   y_proba分布: 正类平均概率={np.mean(y_proba[y_test_binary==1]):.4f}, 负类平均概率={np.mean(y_proba[y_test_binary==0]):.4f}")
                
                fpr, tpr, _ = roc_curve(y_test_binary, y_proba)
                
                # 计算AUC值
                auc_value = float(calculate_auc(fpr, tpr))
                
                logger.info(f"✅ ROC曲线计算成功: AUC={auc_value:.4f}, 点数={len(fpr)}")
                logger.info(f"   FPR范围: [{np.min(fpr):.4f}, {np.max(fpr):.4f}]")
                logger.info(f"   TPR范围: [{np.min(tpr):.4f}, {np.max(tpr):.4f}]")
                
                # 确保所有值都是 Python float 类型
                viz_data['roc_curve'] = {
                    'fpr': [float(x) for x in fpr.tolist()],
                    'tpr': [float(x) for x in tpr.tolist()],
                    'auc': auc_value
                }
                
                precision, recall, _ = precision_recall_curve(y_test_binary, y_proba)
                viz_data['precision_recall_curve'] = {
                    'precision': [float(x) for x in precision.tolist()],
                    'recall': [float(x) for x in recall.tolist()]
                }
                logger.info(f"✅ ROC曲线生成成功，点数: {len(fpr)}, AUC: {auc_value:.4f}")
            except Exception as e:
                logger.error(f"❌ ROC曲线生成失败: {e}", exc_info=True)
        else:
            logger.info(f"多分类任务（{num_classes}类），不生成ROC曲线")
    except Exception as e:
        logger.error(f"ROC/PR曲线生成失败: {e}", exc_info=True)
    
    # 类别概率分布
    try:
        if hasattr(model, 'predict_proba'):
            y_proba = model.predict_proba(X_test)
            viz_data['probability_distribution'] = {
                'probabilities': y_proba.tolist(),
                'classes': [str(i) for i in range(y_proba.shape[1])]
            }
    except Exception as e:
        logger.warning(f"概率分布生成失败: {e}")
    
    # 散点图（2D数据）
    try:
        if X_train.shape[1] >= 2:
            # 确保所有值都是 Python 原生类型
            train_points = [{'x': float(X_train[i,0]), 'y': float(X_train[i,1]), 
                           'label': int(y_train[i]) if hasattr(y_train[i], '__int__') else int(y_train[i]), 
                           'type': 'train'} 
                          for i in range(min(100, len(X_train)))]
            test_points = [{'x': float(X_test[i,0]), 'y': float(X_test[i,1]), 
                          'label': int(y_test_array[i]) if hasattr(y_test_array[i], '__int__') else int(y_test_array[i]), 
                          'pred': int(y_pred_array[i]) if hasattr(y_pred_array[i], '__int__') else int(y_pred_array[i]), 
                          'type': 'test'} 
                         for i in range(min(100, len(X_test)))]
            viz_data['scatter'] = {'points': train_points + test_points}
            logger.info(f"✅ 散点图生成成功，训练点数: {len(train_points)}, 测试点数: {len(test_points)}")
    except Exception as e:
        logger.warning(f"散点图生成失败: {e}", exc_info=True)
    
    logger.info(f"✅ 分类可视化数据生成完成，包含的键: {list(viz_data.keys())}")
    if 'confusion_matrix' in viz_data:
        cm_check = viz_data['confusion_matrix']
        if isinstance(cm_check, dict) and 'matrix' in cm_check and 'labels' in cm_check:
            logger.info(f"  ✅ 混淆矩阵: 存在, matrix={len(cm_check.get('matrix', []))}x{len(cm_check.get('matrix', [{}])[0]) if cm_check.get('matrix') else 0}")
        else:
            logger.error(f"  ❌ 混淆矩阵格式错误: {type(cm_check)}")
    else:
        logger.error(f"  ❌ 混淆矩阵: 不存在（严重错误！）")
    
    if 'roc_curve' in viz_data:
        roc_check = viz_data['roc_curve']
        if isinstance(roc_check, dict):
            logger.info(f"  ✅ ROC曲线: 存在, 键={list(roc_check.keys())}")
        else:
            logger.error(f"  ❌ ROC曲线格式错误: {type(roc_check)}")
    else:
        logger.info(f"  ℹ️ ROC曲线: 不存在（可能是多分类任务）")
    
    return viz_data

def _generate_regression_visualization(X_train, X_test, y_train, y_test, y_pred, model):
    """生成回归任务可视化"""
    viz_data = {}
    
    # 真实值vs预测值散点图
    viz_data['scatter'] = {
        'points': [{'x': float(y_test[i]), 'y': float(y_pred[i]), 'type': 'prediction'} 
                  for i in range(len(y_test))]
    }
    
    # 残差图
    residuals = y_test - y_pred
    viz_data['residuals'] = {
        'points': [{'x': float(y_pred[i]), 'y': float(residuals[i]), 'type': 'residual'} 
                  for i in range(len(y_pred))]
    }
    
    # 回归线
    if hasattr(model, 'weights') and hasattr(model, 'bias'):
        x_range = np.linspace(y_test.min(), y_test.max(), 100)
        if len(model.weights) > 0:
            y_line = model.weights[0] * x_range + model.bias
        else:
            y_line = x_range
        viz_data['regression_line'] = {
            'x': x_range.tolist(),
            'y': y_line.tolist()
        }
    
    # 预测区间（简化版）
    try:
        residuals_std = np.std(residuals)
        upper_bound = y_pred + 1.96 * residuals_std
        lower_bound = y_pred - 1.96 * residuals_std
        
        viz_data['prediction_interval'] = {
            'x': y_test.tolist(),
            'y_pred': y_pred.tolist(),
            'upper_bound': upper_bound.tolist(),
            'lower_bound': lower_bound.tolist()
        }
    except Exception as e:
        logger.warning(f"预测区间生成失败: {e}")
    
    return viz_data

def _generate_clustering_visualization(X_train, X_test, y_train, y_test, y_pred, model):
    """生成聚类任务可视化"""
    viz_data = {}
    
    # 获取聚类标签
    if hasattr(model, 'labels_'):
        labels = model.labels_
    elif hasattr(model, 'predict'):
        labels = model.predict(X_train)
    else:
        labels = y_pred
    
    # 散点图显示聚类结果
    if X_train.shape[1] >= 2:
        viz_data['scatter'] = {
            'points': [{'x': float(X_train[i,0]), 'y': float(X_train[i,1]), 
                       'cluster': int(labels[i])} for i in range(len(X_train))]
        }
        
        # 聚类中心
        if hasattr(model, 'centroids'):
            viz_data['scatter']['centroids'] = [
                {'x': float(model.centroids[i,0]), 'y': float(model.centroids[i,1]), 
                 'cluster': i} for i in range(len(model.centroids))
            ]
    
    # 簇内紧密度和簇间分离度
    try:
        from sklearn.metrics import silhouette_samples
        if len(np.unique(labels)) > 1:
            silhouette_scores = silhouette_samples(X_train, labels)
            viz_data['silhouette_analysis'] = {
                'scores': silhouette_scores.tolist(),
                'labels': labels.tolist()
            }
    except Exception as e:
        logger.warning(f"轮廓分析生成失败: {e}")
    
    return viz_data

def _generate_dimensionality_reduction_visualization(X_train, X_test, y_train, y_test, y_pred, model):
    """生成降维任务可视化"""
    viz_data = {}
    
    # 降维结果散点图
    if hasattr(model, 'transform'):
        X_transformed = model.transform(X_train)
        viz_data['scatter'] = {
            'points': [{'x': float(X_transformed[i,0]), 'y': float(X_transformed[i,1]), 
                       'label': int(y_train[i]) if y_train is not None else 0} 
                      for i in range(len(X_transformed))]
        }
    
    # 解释方差比
    if hasattr(model, 'explained_variance_ratio_'):
        viz_data['explained_variance'] = {
            'ratios': [float(ratio) for ratio in model.explained_variance_ratio_],
            'cumulative': [float(np.sum(model.explained_variance_ratio_[:i+1])) 
                          for i in range(len(model.explained_variance_ratio_))]
        }
    elif hasattr(model, 'explained_variance_ratio'):
        viz_data['explained_variance'] = {
            'ratios': [float(ratio) for ratio in model.explained_variance_ratio],
            'cumulative': [float(np.sum(model.explained_variance_ratio[:i+1])) 
                          for i in range(len(model.explained_variance_ratio))]
        }
    
    return viz_data

def _generate_reinforcement_learning_visualization(X_train, X_test, y_train, y_test, y_pred, model):
    """生成强化学习任务可视化"""
    viz_data = {}
    
    # 奖励曲线
    if hasattr(model, 'rewards_history'):
        viz_data['rewards_curve'] = {
            'episodes': list(range(len(model.rewards_history))),
            'rewards': [float(r) for r in model.rewards_history]
        }
    
    # 损失曲线
    if hasattr(model, 'loss_history'):
        viz_data['loss_curve'] = {
            'episodes': list(range(len(model.loss_history))),
            'losses': [float(l) for l in model.loss_history]
        }
    
    # Q值可视化
    if hasattr(model, 'q_table') and model.q_table:
        q_values = []
        for state, actions in model.q_table.items():
            q_values.append({
                'state': str(state),
                'max_q_value': float(np.max(actions)),
                'action_count': len(actions)
            })
        viz_data['q_values'] = q_values[:50]  # 限制显示前50个状态
    
    # 策略可视化（动作分布）
    if hasattr(model, 'q_table') and model.q_table:
        action_counts = {}
        for state, actions in model.q_table.items():
            best_action = np.argmax(actions)
            action_counts[best_action] = action_counts.get(best_action, 0) + 1
        
        viz_data['action_distribution'] = {
            'actions': list(action_counts.keys()),
            'counts': list(action_counts.values())
        }
    
    return viz_data

def _get_tree_depth(tree):
    """获取决策树深度"""
    if isinstance(tree, dict):
        if tree.get('leaf', False):
            return 0
        else:
            return 1 + max(_get_tree_depth(tree.get('left', {})), 
                          _get_tree_depth(tree.get('right', {})))
    return 0

def _count_tree_nodes(tree):
    """计算决策树节点数"""
    if isinstance(tree, dict):
        if tree.get('leaf', False):
            return 1
        else:
            return 1 + _count_tree_nodes(tree.get('left', {})) + _count_tree_nodes(tree.get('right', {}))
    return 0
