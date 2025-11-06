<template>
  <div class="min-h-screen bg-gray-100">
    <!-- 顶部导航栏 -->
    <header class="bg-white shadow-sm border-b">
      <div class="px-6 py-4">
        <h1 class="text-2xl font-bold text-gray-900">AutoML 自动机器学习平台</h1>
        <p class="text-gray-600 mt-1">智能算法选择与可视化分析</p>
      </div>
    </header>

    <!-- 主要内容区域 -->
    <div class="flex flex-col lg:flex-row h-screen">
      <!-- 左侧控制面板 -->
      <div class="w-full lg:w-1/2 bg-white shadow-lg overflow-y-auto">
        <div class="p-6 space-y-6">
          <!-- 数据集选择 -->
          <DatasetSelector 
            :datasets="datasets"
            :current-dataset="currentDataset"
            @dataset-selected="handleDatasetSelected"
            @dataset-uploaded="handleDatasetUploaded"
          />
          
          <!-- 数据分割控制 -->
          <DataSplitControls 
            v-model:split-ratios="splitRatios"
            v-model:random-seed="randomSeed"
            v-model:shuffle="shuffle"
          />
          
          <!-- 预处理控制 -->
          <PreprocessControls 
            v-if="currentDataset"
            :dataset="currentDataset"
            v-model:selected-features="selectedFeatures"
            v-model:selected-label="selectedLabel"
            v-model:preprocess-options="preprocessOptions"
          />
          
          <!-- 算法选择 -->
          <AlgorithmList 
            v-if="currentDataset"
            :algorithms="availableAlgorithms"
            v-model:selected-algorithm="currentAlgorithm"
            @algorithm-selected="handleAlgorithmSelected"
          />
          
                 <!-- 超参数编辑器 -->
                 <HyperparamEditor 
                   v-if="currentAlgorithm"
                   :algorithm-id="currentAlgorithm"
                   :hyperparams="getAlgorithmHyperparamsConfig(currentAlgorithm)"
                   v-model="hyperparams"
                 />
          
          <!-- 训练控制 -->
          <TrainButton 
            :disabled="!canStartTraining"
            :training="currentTraining"
            :real-time-mode="realTimeMode"
            @start-training="handleStartTraining"
            @toggle-realtime="toggleRealTime"
          />
        </div>
      </div>

      <!-- 右侧可视化画布 -->
      <div class="w-full lg:w-1/2 bg-gray-50">
        <VisualCanvas 
          :visualization-data="visualizationData"
          :training-status="currentTraining?.status"
          :metrics="currentTraining?.metrics"
          :dataset="currentDataset"
          :algorithm="currentAlgorithm"
          :training-message="currentTraining?.message"
          :training-logs="currentTraining?.logs || []"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
// import { useMLStore } from '../stores/useMLStore'
import DatasetSelector from '../components/DatasetSelector.vue'
import DataSplitControls from '../components/DataSplitControls.vue'
import PreprocessControls from '../components/PreprocessControls.vue'
import AlgorithmList from '../components/AlgorithmList.vue'
import HyperparamEditor from '../components/HyperparamEditor.vue'
import TrainButton from '../components/TrainButton.vue'
import VisualCanvas from '../components/VisualCanvas.vue'

// const store = useMLStore()

// 响应式数据
const datasets = ref({
  'iris': {
    id: 'iris',
    name: 'Iris 鸢尾花数据集',
    shape: [150, 5],
    task_type: 'classification',
    features: ['sepal_length', 'sepal_width', 'petal_length', 'petal_width'],
    target_column: 'species',
    preview: [
      { sepal_length: 5.1, sepal_width: 3.5, petal_length: 1.4, petal_width: 0.2, species: 'setosa' },
      { sepal_length: 4.9, sepal_width: 3.0, petal_length: 1.4, petal_width: 0.2, species: 'setosa' }
    ]
  }
})
const currentDataset = ref(null)
const selectedFeatures = ref([])
const selectedLabel = ref('')
const currentAlgorithm = ref('')
const hyperparams = ref({})
const splitRatios = ref({ train: 0.7, val: 0.15, test: 0.15 })
const randomSeed = ref(42)
const shuffle = ref(true)
const preprocessOptions = ref({
  standardize: true,
  handleMissing: true,
  removeOutliers: false
})
const realTimeMode = ref(false)

// 模拟状态
const currentTraining = ref(null)
const visualizationData = ref({})
const availableAlgorithms = ref([])
const algorithmCategories = ref({})

// 计算属性
const canStartTraining = computed(() => {
  // 基础条件：数据集和算法必须选择
  if (!currentDataset.value || !currentAlgorithm.value) {
    return false
  }
  
  // 如果正在训练，不允许开始新训练
  if (currentTraining.value && currentTraining.value.status === 'training') {
    return false
  }
  
  // 对于有监督学习（分类、回归），需要特征和目标变量
  // 对于无监督学习（聚类），只需要特征
  // 对于强化学习，可能不需要目标变量
  const taskType = currentDataset.value.task_type
  
  if (taskType === 'clustering' || taskType === 'dimensionality_reduction') {
    // 无监督学习：只需要特征
    return selectedFeatures.value.length > 0
  } else if (taskType === 'reinforcement_learning') {
    // 强化学习：可能需要特殊处理
    return selectedFeatures.value.length > 0
  } else {
    // 有监督学习：需要特征和目标变量
    return selectedFeatures.value.length > 0 && selectedLabel.value
  }
})

// 辅助函数
const getTaskTypeLabel = (taskType) => {
  const labels = {
    'classification': '分类',
    'regression': '回归',
    'clustering': '聚类',
    'text_classification': '文本分类',
    'reinforcement_learning': '强化学习'
  }
  return labels[taskType] || taskType
}

const selectDataset = (datasetId) => {
  currentDataset.value = datasets.value[datasetId]
  
  console.log('[selectDataset] 选择数据集:', datasetId)
  console.log('[selectDataset] 数据集对象:', currentDataset.value)
  
  // 重置相关状态
  if (currentDataset.value) {
    // 获取所有可用特征
    const allFeatures = currentDataset.value.features || []
    const targetCol = currentDataset.value.target_column
    const taskType = currentDataset.value.task_type
    
    console.log('[selectDataset] 特征列表:', allFeatures)
    console.log('[selectDataset] 目标列:', targetCol)
    console.log('[selectDataset] 任务类型:', taskType)
    
    // 对于无监督学习，可以选择所有特征
    // 对于有监督学习，排除目标列
    if (taskType === 'clustering' || taskType === 'dimensionality_reduction') {
      // 无监督学习：默认选择所有特征
      selectedFeatures.value = [...allFeatures]
      selectedLabel.value = '' // 无监督学习不需要目标变量
    } else {
      // 有监督学习：排除目标列
      if (targetCol && allFeatures.includes(targetCol)) {
        selectedFeatures.value = allFeatures.filter(f => f !== targetCol)
      } else {
        // 如果没有目标列或目标列不在特征列表中，选择所有特征
        selectedFeatures.value = [...allFeatures]
      }
      // 设置目标变量（如果有）
      selectedLabel.value = targetCol || ''
    }
    
    console.log('[selectDataset] 最终选择的特征:', selectedFeatures.value)
    console.log('[selectDataset] 最终选择的目标变量:', selectedLabel.value)
  } else {
    console.warn('[selectDataset] 数据集不存在:', datasetId)
    selectedFeatures.value = []
    selectedLabel.value = ''
  }
  
  currentAlgorithm.value = ''
  hyperparams.value = {}
}

// 事件处理
const handleDatasetSelected = (datasetId) => {
  selectDataset(datasetId)
}

const handleDatasetUploaded = async (file) => {
  console.log('上传数据集:', file.name)
  
  try {
    // 创建FormData
    const formData = new FormData()
    formData.append('file', file)
    
    // 上传文件
    const response = await fetch('/api/datasets/upload', {
      method: 'POST',
      body: formData
    })
    
    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail || '上传失败')
    }
    
    const result = await response.json()
    
    // 更新数据集列表
    datasets.value[result.dataset_id] = {
      id: result.dataset_id,
      name: result.dataset_info.name,
      shape: result.dataset_info.shape,
      task_type: result.dataset_info.task_type,
      features: result.dataset_info.features,
      target_column: result.dataset_info.target_column,
      preview: result.dataset_info.preview,
      isUploaded: true
    }
    
    // 自动选择新上传的数据集
    handleDatasetSelected(result.dataset_id)
    
    alert(`文件上传成功！\n文件名: ${file.name}\n任务类型: ${getTaskTypeLabel(result.dataset_info.task_type)}\n数据形状: ${result.dataset_info.shape[0]} 行 × ${result.dataset_info.shape[1]} 列`)
    
  } catch (error) {
    console.error('上传失败:', error)
    alert(`上传失败: ${error.message}`)
  }
}

const handleAlgorithmSelected = (algorithmId) => {
  currentAlgorithm.value = algorithmId
  
  // 设置默认超参数
  hyperparams.value = getAlgorithmHyperparams(algorithmId)
}

const updateHyperparams = (newHyperparams) => {
  hyperparams.value = newHyperparams
  
  // 实时调参模式
  if (realTimeMode.value && canStartTraining.value) {
    debounceTraining()
  }
}

const toggleRealTime = () => {
  realTimeMode.value = !realTimeMode.value
}

const handleStartTraining = async () => {
  console.log('开始训练...')
  console.log('[handleStartTraining] 当前数据集:', currentDataset.value?.id)
  console.log('[handleStartTraining] 当前算法:', currentAlgorithm.value)
  console.log('[handleStartTraining] 选择的特征:', selectedFeatures.value)
  console.log('[handleStartTraining] 选择的标签:', selectedLabel.value)
  console.log('[handleStartTraining] 超参数:', hyperparams.value)
  
  // 重置可视化数据
  visualizationData.value = {}
  
  currentTraining.value = {
    status: 'training',
    progress: 0,
    message: '正在训练模型...',
    logs: []
  }
  
  try {
    // 调用后端训练 API - 注意路径是 /api/train/ 而不是 /api/training/
    const response = await fetch('/api/train/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        dataset_id: currentDataset.value?.id,
        algorithm: currentAlgorithm.value,
        features: selectedFeatures.value,
        label: selectedLabel.value,
        hyperparams: hyperparams.value,
        split_ratios: {
          train: splitRatios.value.train || 0.7,
          test: splitRatios.value.test || 0.2,
          validation: splitRatios.value.val || 0.1
        },
        random_seed: randomSeed.value || 42,
        shuffle: shuffle.value !== false
      })
    })
    
    if (!response.ok) {
      // 尝试获取详细的错误信息
      let errorDetail = response.statusText
      try {
        const errorData = await response.json()
        if (errorData.detail) {
          errorDetail = errorData.detail
        } else if (errorData.message) {
          errorDetail = errorData.message
        } else {
          errorDetail = JSON.stringify(errorData)
        }
      } catch (e) {
        // 如果无法解析JSON，使用状态文本
        errorDetail = response.statusText
      }
      throw new Error(`训练请求失败: ${errorDetail}`)
    }
    
    const result = await response.json()
    console.log('[handleStartTraining] 训练任务已创建:', result.training_id)
    
    // 开始轮询训练状态
    const trainingId = result.training_id
    pollTrainingStatus(trainingId)
    
  } catch (error) {
    console.error('[handleStartTraining] ❌ 训练启动失败:', error)
    console.error('[handleStartTraining] 错误详情:', error.message)
    
    // API调用失败，显示错误信息，不再使用模拟训练
    currentTraining.value.status = 'failed'
    currentTraining.value.message = `训练启动失败: ${error.message || '未知错误'}`
    currentTraining.value.progress = 0
    
    // 提示用户检查后端服务是否运行
    console.error('[handleStartTraining] ⚠️ 请检查：')
    console.error('1. 后端服务是否在 http://localhost:8000 运行')
    console.error('2. API路径是否正确：/api/train/')
    console.error('3. 网络连接是否正常')
  }
}

// 已移除：生成模拟的性能指标（不再使用，确保使用真实预测结果）
// 注意：此函数已废弃，不应再被调用
const generateMockMetrics_DEPRECATED = () => {
  const taskType = currentDataset.value?.task_type
  
  if (taskType === 'classification') {
    return {
      accuracy: 0.95 + Math.random() * 0.04,
      precision: 0.92 + Math.random() * 0.06,
      recall: 0.88 + Math.random() * 0.08,
      f1_score: 0.90 + Math.random() * 0.08,
      confusion_matrix: {
        true_positive: Math.floor(Math.random() * 50) + 40,
        true_negative: Math.floor(Math.random() * 50) + 40,
        false_positive: Math.floor(Math.random() * 10) + 1,
        false_negative: Math.floor(Math.random() * 10) + 1
      }
    }
  } else if (taskType === 'regression') {
    return {
      r2_score: 0.85 + Math.random() * 0.12,
      mse: 0.1 + Math.random() * 0.5,
      rmse: Math.sqrt(0.1 + Math.random() * 0.5),
      mae: 0.2 + Math.random() * 0.3,
      explained_variance: 0.80 + Math.random() * 0.15
    }
  } else if (taskType === 'clustering') {
    return {
      silhouette_score: 0.3 + Math.random() * 0.4,
      adjusted_rand_score: 0.4 + Math.random() * 0.4,
      homogeneity_score: 0.5 + Math.random() * 0.3,
      completeness_score: 0.5 + Math.random() * 0.3,
      v_measure_score: 0.5 + Math.random() * 0.3,
      calinski_harabasz_score: 100 + Math.random() * 200,
      davies_bouldin_score: 0.5 + Math.random() * 0.5
    }
  }
  
  return {
    accuracy: 0.85 + Math.random() * 0.1,
    precision: 0.80 + Math.random() * 0.15,
    recall: 0.75 + Math.random() * 0.2,
    f1_score: 0.78 + Math.random() * 0.18
  }
}

// 已移除：生成模拟的可视化数据（不再使用，确保使用真实预测结果）
// 注意：此函数已废弃，不应再被调用
const generateMockVisualizationData_DEPRECATED = () => {
  const taskType = currentDataset.value?.task_type
  
  console.log('[generateMockVisualizationData] 任务类型:', taskType)
  
  if (taskType === 'classification') {
    const scatterPoints = Array.from({length: 100}, (_, i) => ({
      x: Math.random() * 10,
      y: Math.random() * 10,
      label: Math.floor(Math.random() * 3),
      pred: Math.floor(Math.random() * 3),
      type: i < 70 ? 'train' : 'test'
    }))
    
    return {
      scatter: {
        points: scatterPoints
      },
      confusion_matrix: {
        matrix: [
          [45, 3, 2],
          [2, 38, 4],
          [1, 2, 5]
        ],
        labels: ['Class 0', 'Class 1', 'Class 2']
      },
      roc_curve: {
        fpr: Array.from({length: 51}, (_, i) => {
          const fpr = i / 50
          return fpr > 1 ? 1 : fpr
        }),
        tpr: Array.from({length: 51}, (_, i) => {
          const fpr = i / 50
          const tpr = Math.sqrt(fpr > 1 ? 1 : fpr) + (Math.random() - 0.5) * 0.05
          return Math.max(0, Math.min(1, tpr))
        })
      }
      // 注意：training_history 已移除，现在使用后端返回的真实训练历史数据
    }
  } else if (taskType === 'regression') {
    const x = Array.from({length: 50}, (_, i) => i)
    const y_true = x.map(val => val * 2 + Math.random() * 5)
    const y_pred = x.map(val => val * 2.1 + Math.random() * 3)
    
    const scatterPoints = Array.from({length: 50}, (_, i) => ({
      x: y_true[i],
      y: y_pred[i],
      type: i < 35 ? 'train' : 'test'
    }))
    
    return {
      regression_plot: Array.from({length: 50}, (_, i) => ({
        x: x[i],
        y_true: y_true[i],
        y_pred: y_pred[i]
      })),
      scatter: {
        points: scatterPoints
      }
      // 注意：training_history 已移除，现在使用后端返回的真实训练历史数据
    }
  } else if (taskType === 'clustering') {
    const points = Array.from({length: 150}, () => ({
      x: Math.random() * 10,
      y: Math.random() * 10,
      cluster: Math.floor(Math.random() * 3)
    }))
    
    return {
      clustering: {
        points: points,
        clusters: 3,
        centroids: [
          {x: 2, y: 2},
          {x: 6, y: 6},
          {x: 8, y: 2}
        ]
      },
      scatter: {
        points: points.map(p => ({ ...p, type: 'clustering' }))
      }
    }
  }
  
  // 默认返回
  const scatterPoints = Array.from({length: 50}, (_, i) => ({
    x: Math.random() * 10,
    y: Math.random() * 10,
    label: Math.floor(Math.random() * 2),
    type: i < 35 ? 'train' : 'test'
  }))
  
  return {
    scatter: {
      points: scatterPoints
    }
  }
}

// 实时调参的防抖处理
let trainingTimeout = null
const debounceTraining = () => {
  clearTimeout(trainingTimeout)
  trainingTimeout = setTimeout(() => {
    if (canStartTraining.value) {
      handleStartTraining()
    }
  }, 1000) // 1秒防抖
}

// 轮询训练状态
const pollTrainingStatus = async (trainingId) => {
  console.log('[pollTrainingStatus] 开始轮询训练状态:', trainingId)
  
  const pollInterval = setInterval(async () => {
    try {
      const response = await fetch(`/api/train/${trainingId}/status`)
      if (!response.ok) {
        throw new Error(`获取训练状态失败: ${response.statusText}`)
      }
      
      const status = await response.json()
      console.log('[pollTrainingStatus] 训练状态:', status.status, '进度:', status.progress)
      
      currentTraining.value = {
        status: status.status,
        progress: status.progress || 0,
        message: status.message || '训练中...',
        logs: status.logs || [],
        metrics: status.metrics || null
      }
      
      console.log('[pollTrainingStatus] 训练状态更新:', {
        status: status.status,
        progress: status.progress,
        hasMetrics: !!status.metrics
      })
      
      // 如果训练完成，获取可视化数据
      if (status.status === 'completed') {
        clearInterval(pollInterval)
        console.log('[pollTrainingStatus] 训练完成，获取可视化数据...')
        console.log('[pollTrainingStatus] 当前metrics:', status.metrics)
        
        // 确保metrics已更新到currentTraining
        if (status.metrics) {
          currentTraining.value.metrics = status.metrics
          console.log('[pollTrainingStatus] ✅ metrics已更新:', currentTraining.value.metrics)
        }
        
        try {
          const vizResponse = await fetch(`/api/train/${trainingId}/visual`)
          if (vizResponse.ok) {
            const vizData = await vizResponse.json()
            console.log('[pollTrainingStatus] ✅ 获取到的可视化数据:', vizData)
            console.log('[pollTrainingStatus] 可视化数据键:', Object.keys(vizData || {}))
            console.log('[pollTrainingStatus] 混淆矩阵:', vizData?.confusion_matrix)
            console.log('[pollTrainingStatus] ROC曲线:', vizData?.roc_curve)
            
            // 确保数据不为空
            if (vizData && typeof vizData === 'object' && Object.keys(vizData).length > 0) {
              // 使用 Vue 的响应式更新
              visualizationData.value = { ...vizData }
              console.log('[pollTrainingStatus] ✅ 可视化数据已设置')
              console.log('[pollTrainingStatus] 当前可视化数据:', JSON.parse(JSON.stringify(visualizationData.value)))
              console.log('[pollTrainingStatus] 混淆矩阵存在?:', !!visualizationData.value.confusion_matrix)
              console.log('[pollTrainingStatus] ROC曲线存在?:', !!visualizationData.value.roc_curve)
              
              // 触发响应式更新
              nextTick(() => {
                console.log('[pollTrainingStatus] nextTick后，可视化数据:', visualizationData.value)
              })
            } else {
              console.warn('[pollTrainingStatus] ⚠️ 可视化数据为空或格式不正确:', vizData)
              // 即使可视化数据为空，也保持为空对象，让前端显示"无数据"提示
              visualizationData.value = {}
            }
          } else {
            const errorText = await vizResponse.text()
            console.error('[pollTrainingStatus] ❌ 获取可视化数据失败:', vizResponse.status, vizResponse.statusText, errorText)
            // 如果获取失败，保持为空，让前端显示错误提示
            visualizationData.value = {}
          }
        } catch (error) {
          console.error('[pollTrainingStatus] ❌ 获取可视化数据错误:', error)
          console.error('[pollTrainingStatus] 错误详情:', error.message, error.stack)
          // 如果获取失败，保持为空，让前端显示错误提示
          visualizationData.value = {}
        }
      } else if (status.status === 'failed') {
        clearInterval(pollInterval)
        console.error('[pollTrainingStatus] ❌ 训练失败')
        console.error('[pollTrainingStatus] 失败消息:', status.message)
        console.error('[pollTrainingStatus] 失败日志:', status.logs)
        
        // 显示详细的错误信息
        if (status.logs && status.logs.length > 0) {
          const errorLogs = status.logs.filter(log => log.toLowerCase().includes('error') || log.toLowerCase().includes('失败') || log.toLowerCase().includes('exception'))
          if (errorLogs.length > 0) {
            console.error('[pollTrainingStatus] 关键错误:', errorLogs)
          }
        }
      }
    } catch (error) {
      console.error('[pollTrainingStatus] 轮询错误:', error)
      clearInterval(pollInterval)
    }
  }, 1000) // 每秒轮询一次
}

// 监听超参数变化（实时调参）
watch([hyperparams, splitRatios], () => {
  if (realTimeMode.value && canStartTraining.value) {
    debounceTraining()
  }
}, { deep: true })

// 获取算法列表
const fetchAlgorithms = async () => {
  try {
    const response = await fetch('/api/algorithms')
    if (response.ok) {
      const data = await response.json()
      algorithmCategories.value = data
      
      // 提取所有算法到一个扁平列表
      const allAlgorithms = []
      for (const category in data) {
        for (const subcategory in data[category]) {
          if (Array.isArray(data[category][subcategory])) {
            allAlgorithms.push(...data[category][subcategory])
          }
        }
      }
      availableAlgorithms.value = allAlgorithms
      
      console.log('算法列表加载成功:', allAlgorithms.length, '个算法')
    } else {
      console.error('获取算法列表失败:', response.statusText)
    }
  } catch (error) {
    console.error('获取算法列表错误:', error)
  }
}

// 获取算法超参数配置（用于编辑器显示）
const getAlgorithmHyperparamsConfig = (algorithmId) => {
  const algorithm = availableAlgorithms.value.find(a => a.id === algorithmId)
  if (algorithm && algorithm.hyperparams) {
    return algorithm.hyperparams
  }
  return {}
}

// 获取算法超参数默认值（用于初始化）
const getAlgorithmHyperparams = (algorithmId) => {
  const algorithm = availableAlgorithms.value.find(a => a.id === algorithmId)
  if (algorithm && algorithm.hyperparams) {
    const params = {}
    for (const [key, config] of Object.entries(algorithm.hyperparams)) {
      params[key] = config.default
    }
    return params
  }
  return {}
}

// 获取数据集列表
const fetchDatasets = async () => {
  try {
    const response = await fetch('/api/datasets')
    if (response.ok) {
      const data = await response.json()
      datasets.value = data
      console.log('数据集列表加载成功:', Object.keys(data).length, '个数据集')
      console.log('数据集详情:', data)
      
      // 检查数据集结构
      for (const [id, dataset] of Object.entries(data)) {
        console.log(`数据集 ${id}:`, {
          hasFeatures: !!dataset.features,
          featuresLength: dataset.features?.length || 0,
          hasTargetColumn: !!dataset.target_column,
          taskType: dataset.task_type
        })
      }
    } else {
      console.error('获取数据集列表失败:', response.statusText)
    }
  } catch (error) {
    console.error('获取数据集列表错误:', error)
  }
}

// 生命周期
onMounted(() => {
  console.log('AutoML Dashboard 已加载')
  fetchDatasets()
  fetchAlgorithms()
})
</script>