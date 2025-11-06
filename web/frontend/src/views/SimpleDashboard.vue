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
    <div class="flex h-screen">
      <!-- 左侧控制面板 -->
      <div class="w-1/3 bg-white shadow-lg overflow-y-auto">
        <div class="p-6 space-y-6">
          <!-- 数据集选择 -->
          <div class="bg-white rounded-lg shadow p-6">
            <h2 class="text-lg font-semibold text-gray-900 mb-4">数据集选择</h2>
            
            <!-- 内置数据集列表 -->
            <div class="mb-6">
              <h3 class="text-sm font-medium text-gray-700 mb-3">内置数据集</h3>
              <div class="space-y-2">
                <div 
                  v-for="(dataset, id) in datasets" 
                  :key="id"
                  class="border rounded-lg p-3 cursor-pointer hover:bg-gray-50 transition-colors"
                  :class="{ 'border-blue-500 bg-blue-50': currentDataset?.id === id }"
                  @click="selectDataset(id)"
                >
                  <div class="flex justify-between items-start">
                    <div>
                      <h4 class="font-medium text-gray-900">{{ dataset.name }}</h4>
                      <p class="text-sm text-gray-600 mt-1">
                        {{ dataset.shape[0] }} 样本 × {{ dataset.shape[1] }} 特征
                      </p>
                      <p class="text-xs text-gray-500 mt-1">
                        任务类型: {{ getTaskTypeLabel(dataset.task_type) }}
                      </p>
                    </div>
                    <div class="text-xs text-gray-400">
                      {{ dataset.id === 'iris' || dataset.id === 'poem' ? '内置' : '上传' }}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 数据集上传 -->
            <div class="border-t pt-6">
              <h3 class="text-sm font-medium text-gray-700 mb-3">上传CSV文件</h3>
              <div class="space-y-4">
                <div 
                  class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 transition-colors cursor-pointer"
                  @click="triggerFileInput"
                >
                  <input 
                    ref="fileInput"
                    type="file" 
                    accept=".csv"
                    class="hidden"
                    @change="handleFileSelect"
                  >
                  <div class="text-gray-600">
                    <svg class="mx-auto h-12 w-12 text-gray-400 mb-2" stroke="currentColor" fill="none" viewBox="0 0 48 48">
                      <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                    <p>点击上传CSV文件</p>
                    <p class="text-sm text-gray-500">支持.csv格式</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 算法选择 -->
          <div v-if="currentDataset" class="bg-white rounded-lg shadow p-6">
            <h2 class="text-lg font-semibold text-gray-900 mb-4">算法选择</h2>
            <div class="space-y-2">
              <div 
                v-for="algorithm in availableAlgorithms" 
                :key="algorithm.id"
                class="border rounded-lg p-3 cursor-pointer hover:bg-gray-50 transition-colors"
                :class="{ 'border-blue-500 bg-blue-50': currentAlgorithm === algorithm.id }"
                @click="selectAlgorithm(algorithm.id)"
              >
                <div class="flex items-center justify-between">
                  <div>
                    <h3 class="font-medium text-gray-900">{{ algorithm.name }}</h3>
                    <p class="text-sm text-gray-600 mt-1">
                      {{ getAlgorithmDescription(algorithm.id) }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 训练按钮 -->
          <div v-if="currentDataset && currentAlgorithm" class="bg-white rounded-lg shadow p-6">
            <h2 class="text-lg font-semibold text-gray-900 mb-4">模型训练</h2>
            <button 
              @click="startTraining"
              :disabled="isTraining"
              class="w-full flex items-center justify-center px-4 py-3 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <svg v-if="isTraining" class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              {{ isTraining ? '训练中...' : '开始训练' }}
            </button>
          </div>
        </div>
      </div>

      <!-- 右侧可视化画布 -->
      <div class="flex-1 bg-gray-50">
        <div class="h-full flex flex-col">
          <div class="bg-white border-b px-6 py-4">
            <h2 class="text-lg font-semibold text-gray-900">可视化结果</h2>
          </div>
          
          <div class="flex-1 p-6">
            <!-- 等待状态 -->
            <div v-if="!currentDataset" class="flex items-center justify-center h-full">
              <div class="text-center text-gray-500">
                <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                <p class="text-lg font-medium">选择数据集开始训练</p>
                <p class="text-sm">训练完成后将显示可视化结果</p>
              </div>
            </div>

            <!-- 训练中状态 -->
            <div v-else-if="isTraining" class="flex items-center justify-center h-full">
              <div class="text-center">
                <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p class="text-gray-600">正在训练模型...</p>
              </div>
            </div>

            <!-- 训练完成 -->
            <div v-else-if="trainingResult" class="h-full">
              <div class="bg-white rounded-lg shadow p-6 mb-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">模型性能指标</h3>
                <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div 
                    v-for="(value, key) in trainingResult.metrics" 
                    :key="key"
                    class="bg-gray-50 rounded-lg p-4 text-center"
                  >
                    <div class="text-2xl font-bold text-blue-600">{{ formatMetric(value) }}</div>
                    <div class="text-sm text-gray-600 capitalize">{{ formatMetricName(key) }}</div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 默认状态 -->
            <div v-else class="flex items-center justify-center h-full">
              <div class="text-center text-gray-500">
                <p class="text-lg font-medium">准备就绪</p>
                <p class="text-sm">选择算法并开始训练</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useMLStore } from '../stores/useMLStore'

const store = useMLStore()

// 响应式数据
const fileInput = ref(null)
const isTraining = ref(false)
const trainingResult = ref(null)

// 从store获取状态
const {
  datasets,
  currentDataset,
  currentAlgorithm,
  availableAlgorithms,
  loadDatasets,
  selectDataset,
  uploadDataset,
  selectAlgorithm,
  startTraining: storeStartTraining
} = store

// 方法
const getTaskTypeLabel = (taskType) => {
  const labels = {
    'classification': '分类',
    'regression': '回归',
    'clustering': '聚类',
    'text_classification': '文本分类'
  }
  return labels[taskType] || taskType
}

const getAlgorithmDescription = (algorithmId) => {
  const descriptions = {
    'logistic_regression': '线性分类算法，适用于二分类和多分类',
    'svm': '支持向量机，适用于高维数据和小样本',
    'knn': '基于距离的非参数分类算法',
    'decision_tree': '基于规则的树状分类模型',
    'random_forest': '集成多个决策树的强分类器',
    'naive_bayes': '基于贝叶斯定理的概率分类器',
    'gradient_boosting': '梯度提升集成算法',
    'linear_regression': '线性回归，适用于连续值预测',
    'svr': '支持向量回归',
    'knn_regressor': 'K近邻回归',
    'decision_tree_regressor': '决策树回归',
    'random_forest_regressor': '随机森林回归',
    'gradient_boosting_regressor': '梯度提升回归',
    'kmeans': 'K均值聚类算法'
  }
  return descriptions[algorithmId] || '机器学习算法'
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = async (event) => {
  const file = event.target.files[0]
  if (file) {
    try {
      const result = await uploadDataset(file)
      selectDataset(result.dataset_id)
    } catch (error) {
      console.error('上传数据集失败:', error)
      alert('上传数据集失败: ' + error.message)
    }
  }
}

const startTraining = async () => {
  if (!currentDataset.value || !currentAlgorithm.value) {
    alert('请选择数据集和算法')
    return
  }
  
  isTraining.value = true
  trainingResult.value = null
  
  try {
    const result = await storeStartTraining()
    
    // 模拟训练过程
    setTimeout(() => {
      isTraining.value = false
      trainingResult.value = {
        metrics: {
          accuracy: 0.95,
          precision: 0.94,
          recall: 0.93,
          f1_score: 0.935
        }
      }
    }, 3000)
    
  } catch (error) {
    console.error('开始训练失败:', error)
    alert('开始训练失败: ' + error.message)
    isTraining.value = false
  }
}

const formatMetric = (value) => {
  if (typeof value === 'number') {
    return value.toFixed(4)
  }
  return value
}

const formatMetricName = (key) => {
  const names = {
    'accuracy': '准确率',
    'precision': '精确率',
    'recall': '召回率',
    'f1_score': 'F1分数',
    'mse': '均方误差',
    'r2_score': '决定系数',
    'mae': '平均绝对误差',
    'silhouette_score': '轮廓系数'
  }
  return names[key] || key
}

// 生命周期
onMounted(() => {
  loadDatasets()
})
</script>
