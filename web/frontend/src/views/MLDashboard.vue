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
                  v-for="dataset in availableDatasets" 
                  :key="dataset.id"
                  class="border rounded-lg p-3 cursor-pointer hover:bg-gray-50 transition-colors"
                  :class="{ 'border-blue-500 bg-blue-50': selectedDataset?.id === dataset.id }"
                  @click="selectDataset(dataset)"
                >
                    <div class="flex justify-between items-start">
                      <div class="flex-1">
                        <h4 class="font-medium text-gray-900">{{ dataset.name }}</h4>
                        <p class="text-sm text-gray-600 mt-1">
                          {{ dataset.shape[0] }} 样本 × {{ dataset.shape[1] }} 特征
                        </p>
                        <p class="text-xs text-gray-500 mt-1">
                          任务类型: {{ getTaskTypeLabel(dataset.task_type) }}
                        </p>
                        <p v-if="dataset.description" class="text-xs text-gray-400 mt-1">
                          {{ dataset.description }}
                        </p>
                      </div>
                      <div class="flex flex-col items-end space-y-1">
                        <div class="text-xs px-2 py-1 rounded-full" 
                             :class="dataset.isUploaded ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'">
                          {{ dataset.isUploaded ? '上传' : '内置' }}
                        </div>
                        <button v-if="dataset.isUploaded" 
                                @click.stop="deleteDataset(dataset)"
                                class="text-xs text-red-600 hover:text-red-800">
                          删除
                        </button>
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
          <div v-if="selectedDataset" class="bg-white rounded-lg shadow p-6">
            <h2 class="text-lg font-semibold text-gray-900 mb-4">算法选择</h2>
            
            <!-- 模型类型选择 -->
            <div class="mb-6">
              <label class="block text-sm font-medium text-gray-700 mb-3">选择模型类型</label>
              <div class="grid grid-cols-2 gap-3">
                <button
                  @click="selectModelType('supervised')"
                  class="p-4 border-2 rounded-lg text-center transition-colors"
                  :class="selectedModelType === 'supervised' 
                    ? 'border-blue-500 bg-blue-50 text-blue-700' 
                    : 'border-gray-200 hover:border-gray-300 text-gray-700'"
                >
                  <div class="flex flex-col items-center">
                    <svg class="h-8 w-8 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                    <span class="font-medium">监督学习</span>
                    <span class="text-xs text-gray-500 mt-1">分类、回归</span>
                  </div>
                </button>
                
                <button
                  @click="selectModelType('unsupervised')"
                  class="p-4 border-2 rounded-lg text-center transition-colors"
                  :class="selectedModelType === 'unsupervised' 
                    ? 'border-green-500 bg-green-50 text-green-700' 
                    : 'border-gray-200 hover:border-gray-300 text-gray-700'"
                >
                  <div class="flex flex-col items-center">
                    <svg class="h-8 w-8 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                    </svg>
                    <span class="font-medium">无监督学习</span>
                    <span class="text-xs text-gray-500 mt-1">聚类、降维</span>
                  </div>
                </button>
              </div>
            </div>

            <!-- 算法列表 -->
            <div v-if="selectedModelType" class="space-y-2">
              <div class="flex items-center justify-between mb-3">
                <h3 class="text-md font-medium text-gray-800">
                  {{ selectedModelType === 'supervised' ? '监督学习算法' : '无监督学习算法' }}
                </h3>
                <span class="text-sm text-gray-500">
                  {{ filteredAlgorithms.length }} 个算法
                </span>
              </div>
              
              <div 
                v-for="algorithm in filteredAlgorithms" 
                :key="algorithm.id"
                class="border rounded-lg p-3 cursor-pointer hover:bg-gray-50 transition-colors"
                :class="{ 'border-blue-500 bg-blue-50': selectedAlgorithm?.id === algorithm.id }"
                @click="selectAlgorithm(algorithm)"
              >
                <div class="flex items-center justify-between">
                  <div class="flex-1">
                    <h4 class="font-medium text-gray-900">{{ algorithm.name }}</h4>
                    <p class="text-sm text-gray-600 mt-1">
                      {{ getAlgorithmDescription(algorithm.id) }}
                    </p>
                    <div class="flex items-center mt-2 space-x-2">
                      <span class="text-xs px-2 py-1 rounded-full"
                            :class="getAlgorithmTypeClass(algorithm.id)">
                        {{ getAlgorithmTypeLabel(algorithm.id) }}
                      </span>
                      <span v-if="algorithm.isCustom" class="text-xs px-2 py-1 rounded-full bg-purple-100 text-purple-800">
                        手写实现
                      </span>
                    </div>
                  </div>
                  <div class="ml-3">
                    <svg class="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                    </svg>
                  </div>
                </div>
              </div>
              
              <!-- 无算法提示 -->
              <div v-if="filteredAlgorithms.length === 0" class="text-center py-8 text-gray-500">
                <svg class="mx-auto h-12 w-12 text-gray-300 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.172 16.172a4 4 0 015.656 0M9 12h6m-6-4h6m2 5.291A7.962 7.962 0 0112 15c-2.34 0-4.29-1.009-5.824-2.709M15 6.291A7.962 7.962 0 0012 5c-2.34 0-4.29 1.009-5.824 2.709" />
                </svg>
                <p class="text-sm">当前数据集不适合{{ selectedModelType === 'supervised' ? '监督学习' : '无监督学习' }}算法</p>
                <p class="text-xs text-gray-400 mt-1">请尝试其他数据集或模型类型</p>
              </div>
            </div>
            
            <!-- 未选择模型类型提示 -->
            <div v-else class="text-center py-8 text-gray-500">
              <svg class="mx-auto h-12 w-12 text-gray-300 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <p class="text-sm">请先选择模型类型</p>
              <p class="text-xs text-gray-400 mt-1">监督学习用于分类和回归，无监督学习用于聚类和降维</p>
            </div>
          </div>

          <!-- 超参数设置 -->
          <div v-if="selectedDataset && selectedAlgorithm" class="bg-white rounded-lg shadow p-6">
            <HyperparamEditor 
              :hyperparams="getAlgorithmHyperparams(selectedAlgorithm.id)"
              v-model="currentHyperparams"
            />
          </div>

          <!-- 训练控制 -->
          <div v-if="selectedDataset && selectedAlgorithm" class="bg-white rounded-lg shadow p-6">
            <h2 class="text-lg font-semibold text-gray-900 mb-4">模型训练</h2>
            <div class="space-y-4">
              <!-- 数据分割设置（仅监督学习显示） -->
              <div v-if="selectedModelType === 'supervised'">
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  训练集比例: {{ trainRatio }}%
                </label>
                <input 
                  type="range" 
                  min="60" 
                  max="90" 
                  step="5"
                  v-model="trainRatio"
                  class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                >
                <div class="flex justify-between text-xs text-gray-500 mt-1">
                  <span>60%</span>
                  <span>90%</span>
                </div>
              </div>

              <!-- 随机种子 -->
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  随机种子: {{ randomSeed }}
                </label>
                <input 
                  type="number" 
                  v-model="randomSeed"
                  min="0"
                  max="9999"
                  class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
              </div>

              <!-- 训练按钮 -->
              <button 
                @click="startTraining"
                :disabled="isTraining || !canStartTraining"
                class="w-full flex items-center justify-center px-4 py-3 border border-transparent text-sm font-medium rounded-md text-white transition-colors"
                :class="canStartTraining && !isTraining 
                  ? 'bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500' 
                  : 'bg-gray-400 cursor-not-allowed'"
              >
                <svg v-if="isTraining" class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                {{ getTrainingButtonText() }}
              </button>
              
              <!-- 训练提示 -->
              <div v-if="!canStartTraining && !isTraining" class="text-center text-sm text-gray-500">
                <p>{{ getTrainingHint() }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧可视化画布 -->
      <div class="flex-1 bg-gray-50">
        <div class="h-full flex flex-col">
          <div class="bg-white border-b px-6 py-4">
            <div class="flex items-center justify-between">
              <h2 class="text-lg font-semibold text-gray-900">可视化结果</h2>
              <div v-if="trainingStatus" class="flex items-center space-x-2">
                <span 
                  class="px-2 py-1 text-xs font-medium rounded-full"
                  :class="getStatusClass(trainingStatus)"
                >
                  {{ getStatusText(trainingStatus) }}
                </span>
              </div>
            </div>
          </div>
          
          <div class="flex-1 p-6">
            <!-- 等待状态 -->
            <div v-if="!selectedDataset" class="flex items-center justify-center h-full">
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
                <p class="text-sm text-gray-500 mt-2">{{ trainingProgress }}%</p>
              </div>
            </div>

            <!-- 训练完成 -->
            <div v-else-if="trainingResult" class="h-full">
              <!-- 性能指标 -->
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

              <!-- 可视化图表 -->
              <div class="bg-white rounded-lg shadow p-6">
                <h3 class="text-lg font-medium text-gray-900 mb-4">训练结果可视化</h3>
                
                <!-- 强化学习可视化 -->
                <div v-if="selectedDataset?.task_type === 'reinforcement_learning'">
                  <RLVisual :visualization-data="trainingResult.visualization_data || {}" />
                </div>
                
                <!-- 其他任务类型可视化 -->
                <div v-else class="h-64 bg-gray-50 rounded-lg flex items-center justify-center">
                  <div class="text-center text-gray-500">
                    <svg class="mx-auto h-12 w-12 text-gray-300 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                    <p>训练完成！</p>
                    <p class="text-sm">使用 {{ selectedAlgorithm?.name }} 算法</p>
                    <p class="text-sm">在 {{ selectedDataset?.name }} 数据集上</p>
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
import RLVisual from '@/components/charts/RLVisual.vue'
import HyperparamEditor from '@/components/HyperparamEditor.vue'

// 响应式数据
const fileInput = ref(null)
const selectedDataset = ref(null)
const selectedAlgorithm = ref(null)
const selectedModelType = ref(null) // 新增：选择的模型类型
const isTraining = ref(false)
const trainingResult = ref(null)
const trainingStatus = ref(null)
const trainingProgress = ref(0)
const trainRatio = ref(70)
const randomSeed = ref(42)
const currentHyperparams = ref({})

// 内置数据集
const availableDatasets = ref([
  {
    id: 'iris',
    name: 'Iris 鸢尾花数据集',
    shape: [150, 5],
    task_type: 'classification',
    description: '经典的鸢尾花分类数据集',
    isUploaded: false
  },
  {
    id: 'poem',
    name: 'Poem 诗歌数据集', 
    shape: [835, 3],
    task_type: 'text_classification',
    description: '诗歌文本分类数据集',
    isUploaded: false
  },
  {
    id: 'wine_red',
    name: '红酒质量数据集',
    shape: [1599, 12],
    task_type: 'regression',
    description: '红酒质量回归数据集',
    isUploaded: false
  },
  {
    id: 'wine_white',
    name: '白酒质量数据集',
    shape: [4898, 12],
    task_type: 'regression',
    description: '白酒质量回归数据集',
    isUploaded: false
  }
])

// 可用算法（根据选择的模型类型过滤）
const filteredAlgorithms = computed(() => {
  if (!selectedDataset.value || !selectedModelType.value) return []
  
  const taskType = selectedDataset.value.task_type
  
  // 根据模型类型和任务类型过滤算法
  if (selectedModelType.value === 'supervised') {
    if (taskType === 'classification') {
      return [
        { id: 'logistic_regression', name: '逻辑回归', isCustom: true },
        { id: 'svm', name: '支持向量机', isCustom: true },
        { id: 'knn', name: 'K近邻', isCustom: true },
        { id: 'decision_tree', name: '决策树', isCustom: true },
        { id: 'random_forest', name: '随机森林', isCustom: true },
        { id: 'naive_bayes', name: '朴素贝叶斯', isCustom: true },
        { id: 'gradient_boosting', name: '梯度提升', isCustom: true }
      ]
    } else if (taskType === 'regression') {
      return [
        { id: 'linear_regression', name: '线性回归', isCustom: true },
        { id: 'svr', name: '支持向量回归', isCustom: false },
        { id: 'knn_regressor', name: 'K近邻回归', isCustom: false },
        { id: 'decision_tree_regressor', name: '决策树回归', isCustom: false },
        { id: 'random_forest_regressor', name: '随机森林回归', isCustom: false },
        { id: 'gradient_boosting_regressor', name: '梯度提升回归', isCustom: false }
      ]
    }
  } else if (selectedModelType.value === 'unsupervised') {
    if (taskType === 'clustering') {
      return [
        { id: 'kmeans', name: 'K-Means聚类', isCustom: true },
        { id: 'dbscan', name: 'DBSCAN聚类', isCustom: false }
      ]
    } else {
      return [
        { id: 'kmeans', name: 'K-Means聚类', isCustom: true },
        { id: 'dbscan', name: 'DBSCAN聚类', isCustom: false },
        { id: 'pca', name: '主成分分析', isCustom: true }
      ]
    }
  }
  
  return []
})

// 可用算法（保持原有逻辑用于兼容）
const availableAlgorithms = computed(() => {
  if (!selectedDataset.value) return []
  
  const taskType = selectedDataset.value.task_type
  const algorithms = {
    'classification': [
      { id: 'logistic_regression', name: '逻辑回归' },
      { id: 'svm', name: '支持向量机' },
      { id: 'knn', name: 'K近邻' },
      { id: 'decision_tree', name: '决策树' },
      { id: 'random_forest', name: '随机森林' },
      { id: 'naive_bayes', name: '朴素贝叶斯' },
      { id: 'gradient_boosting', name: '梯度提升' }
    ],
    'regression': [
      { id: 'linear_regression', name: '线性回归' },
      { id: 'svr', name: '支持向量回归' },
      { id: 'knn_regressor', name: 'K近邻回归' },
      { id: 'decision_tree_regressor', name: '决策树回归' },
      { id: 'random_forest_regressor', name: '随机森林回归' },
      { id: 'gradient_boosting_regressor', name: '梯度提升回归' }
    ],
    'clustering': [
      { id: 'kmeans', name: 'K-Means聚类' },
      { id: 'dbscan', name: 'DBSCAN聚类' }
    ],
    'text_classification': [
      { id: 'naive_bayes', name: '朴素贝叶斯' },
      { id: 'logistic_regression', name: '逻辑回归' },
      { id: 'svm', name: '支持向量机' },
      { id: 'random_forest', name: '随机森林' }
    ],
    'reinforcement_learning': [
      { id: 'q_learning', name: 'Q-Learning' },
      { id: 'dqn', name: '深度Q网络' }
    ]
  }
  return algorithms[taskType] || []
})

// 方法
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
    'kmeans': 'K均值聚类算法',
    'dbscan': '基于密度的聚类算法，可发现任意形状的聚类',
    'q_learning': 'Q-Learning强化学习算法，适用于离散状态空间',
    'dqn': '深度Q网络，结合深度学习和Q-Learning'
  }
  return descriptions[algorithmId] || '机器学习算法'
}

const getAlgorithmTypeLabel = (algorithmId) => {
  const typeLabels = {
    'logistic_regression': '分类',
    'svm': '分类',
    'knn': '分类',
    'decision_tree': '分类',
    'random_forest': '分类',
    'naive_bayes': '分类',
    'gradient_boosting': '分类',
    'linear_regression': '回归',
    'svr': '回归',
    'knn_regressor': '回归',
    'decision_tree_regressor': '回归',
    'random_forest_regressor': '回归',
    'gradient_boosting_regressor': '回归',
    'kmeans': '聚类',
    'dbscan': '聚类',
    'pca': '降维',
    'q_learning': '强化学习',
    'dqn': '强化学习'
  }
  return typeLabels[algorithmId] || '未知'
}

const getAlgorithmTypeClass = (algorithmId) => {
  const typeClasses = {
    'logistic_regression': 'bg-blue-100 text-blue-800',
    'svm': 'bg-blue-100 text-blue-800',
    'knn': 'bg-blue-100 text-blue-800',
    'decision_tree': 'bg-blue-100 text-blue-800',
    'random_forest': 'bg-blue-100 text-blue-800',
    'naive_bayes': 'bg-blue-100 text-blue-800',
    'gradient_boosting': 'bg-blue-100 text-blue-800',
    'linear_regression': 'bg-green-100 text-green-800',
    'svr': 'bg-green-100 text-green-800',
    'knn_regressor': 'bg-green-100 text-green-800',
    'decision_tree_regressor': 'bg-green-100 text-green-800',
    'random_forest_regressor': 'bg-green-100 text-green-800',
    'gradient_boosting_regressor': 'bg-green-100 text-green-800',
    'kmeans': 'bg-purple-100 text-purple-800',
    'dbscan': 'bg-purple-100 text-purple-800',
    'pca': 'bg-orange-100 text-orange-800',
    'q_learning': 'bg-red-100 text-red-800',
    'dqn': 'bg-red-100 text-red-800'
  }
  return typeClasses[algorithmId] || 'bg-gray-100 text-gray-800'
}

// 计算是否可以开始训练
const canStartTraining = computed(() => {
  return selectedDataset.value && selectedModelType.value && selectedAlgorithm.value
})

// 获取训练按钮文本
const getTrainingButtonText = () => {
  if (isTraining.value) return '训练中...'
  if (!selectedDataset.value) return '请选择数据集'
  if (!selectedModelType.value) return '请选择模型类型'
  if (!selectedAlgorithm.value) return '请选择算法'
  return '开始训练'
}

// 获取训练提示
const getTrainingHint = () => {
  if (!selectedDataset.value) return '请先选择一个数据集'
  if (!selectedModelType.value) return '请选择监督学习或无监督学习'
  if (!selectedAlgorithm.value) return '请选择一个算法'
  return ''
}

const selectDataset = (dataset) => {
  selectedDataset.value = dataset
  selectedAlgorithm.value = null
  selectedModelType.value = null // 重置模型类型选择
  trainingResult.value = null
  trainingStatus.value = null
}

const selectModelType = (modelType) => {
  selectedModelType.value = modelType
  selectedAlgorithm.value = null // 重置算法选择
  currentHyperparams.value = {} // 重置超参数
}

const selectAlgorithm = (algorithm) => {
  selectedAlgorithm.value = algorithm
  // 重置超参数
  currentHyperparams.value = {}
}

const getAlgorithmHyperparams = (algorithmId) => {
  // 这里应该从API获取算法的超参数配置
  // 暂时使用硬编码的配置
  const hyperparamsConfig = {
    'logistic_regression': {
      'max_iter': { type: 'int', default: 1000, min: 100, max: 10000 },
      'C': { type: 'float', default: 1.0, min: 0.01, max: 100.0 }
    },
    'svm': {
      'C': { type: 'float', default: 1.0, min: 0.01, max: 100.0 },
      'kernel': { type: 'str', default: 'rbf', options: ['linear', 'poly', 'rbf', 'sigmoid'] }
    },
    'knn': {
      'n_neighbors': { type: 'int', default: 5, min: 1, max: 50 }
    },
    'random_forest': {
      'n_estimators': { type: 'int', default: 100, min: 10, max: 1000 },
      'max_depth': { type: 'int', default: null, min: 1, max: 50 }
    },
    'kmeans': {
      'n_clusters': { type: 'int', default: 3, min: 2, max: 20 }
    },
    'dbscan': {
      'eps': { type: 'float', default: 0.5, min: 0.1, max: 2.0 },
      'min_samples': { type: 'int', default: 5, min: 2, max: 50 }
    },
    'q_learning': {
      'learning_rate': { type: 'float', default: 0.1, min: 0.01, max: 1.0 },
      'discount_factor': { type: 'float', default: 0.9, min: 0.1, max: 1.0 },
      'epsilon': { type: 'float', default: 0.1, min: 0.01, max: 1.0 }
    },
    'dqn': {
      'learning_rate': { type: 'float', default: 0.001, min: 0.0001, max: 0.1 },
      'discount_factor': { type: 'float', default: 0.95, min: 0.1, max: 1.0 },
      'epsilon': { type: 'float', default: 0.1, min: 0.01, max: 1.0 }
    }
  }
  
  return hyperparamsConfig[algorithmId] || {}
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  
  // 检查文件类型
  if (!file.name.endsWith('.csv')) {
    alert('请选择CSV文件')
    return
  }
  
  // 检查文件大小（10MB限制）
  if (file.size > 10 * 1024 * 1024) {
    alert('文件大小不能超过10MB')
    return
  }
  
  try {
    // 显示上传进度
    const uploadStatus = ref('uploading')
    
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
    availableDatasets.value.push({
      id: result.dataset_id,
      name: result.dataset_info.name,
      shape: result.dataset_info.shape,
      task_type: result.dataset_info.task_type,
      description: `上传的数据集 (${result.file_size} bytes)`,
      isUploaded: true
    })
    
    // 自动选择新上传的数据集
    const newDataset = availableDatasets.value.find(d => d.id === result.dataset_id)
    if (newDataset) {
      selectDataset(newDataset)
    }
    
    alert(`文件上传成功！\n文件名: ${file.name}\n任务类型: ${getTaskTypeLabel(result.dataset_info.task_type)}\n数据形状: ${result.dataset_info.shape[0]} 行 × ${result.dataset_info.shape[1]} 列`)
    
  } catch (error) {
    console.error('上传失败:', error)
    alert(`上传失败: ${error.message}`)
  } finally {
    // 清空文件输入
    event.target.value = ''
  }
}

const deleteDataset = async (dataset) => {
  if (!dataset.isUploaded) {
    alert('只能删除上传的数据集')
    return
  }
  
  if (!confirm(`确定要删除数据集 "${dataset.name}" 吗？此操作不可撤销。`)) {
    return
  }
  
  try {
    const response = await fetch(`/api/datasets/${dataset.id}`, {
      method: 'DELETE'
    })
    
    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail || '删除失败')
    }
    
    // 从列表中移除数据集
    const index = availableDatasets.value.findIndex(d => d.id === dataset.id)
    if (index > -1) {
      availableDatasets.value.splice(index, 1)
    }
    
    // 如果当前选中的是被删除的数据集，清空选择
    if (selectedDataset.value?.id === dataset.id) {
      selectedDataset.value = null
      selectedAlgorithm.value = null
      trainingResult.value = null
      trainingStatus.value = null
    }
    
    alert('数据集删除成功')
    
  } catch (error) {
    console.error('删除失败:', error)
    alert(`删除失败: ${error.message}`)
  }
}

const startTraining = async () => {
  if (!canStartTraining.value) {
    alert('请完成所有必要选择：数据集、模型类型、算法')
    return
  }
  
  isTraining.value = true
  trainingResult.value = null
  trainingStatus.value = 'training'
  trainingProgress.value = 0
  
  // 模拟训练过程
  const progressInterval = setInterval(() => {
    trainingProgress.value += Math.random() * 20
    if (trainingProgress.value >= 100) {
      trainingProgress.value = 100
      clearInterval(progressInterval)
      
      setTimeout(() => {
        isTraining.value = false
        trainingStatus.value = 'completed'
        
        // 模拟训练结果
        trainingResult.value = {
          metrics: {
            accuracy: 0.95 + Math.random() * 0.04,
            precision: 0.93 + Math.random() * 0.05,
            recall: 0.92 + Math.random() * 0.06,
            f1_score: 0.93 + Math.random() * 0.05
          }
        }
      }, 500)
    }
  }, 200)
}

const getStatusClass = (status) => {
  const classes = {
    'training': 'bg-blue-100 text-blue-800',
    'completed': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const getStatusText = (status) => {
  const texts = {
    'training': '训练中',
    'completed': '已完成',
    'failed': '失败'
  }
  return texts[status] || status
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
    'silhouette_score': '轮廓系数',
    'total_rewards': '总奖励',
    'avg_reward': '平均奖励',
    'final_reward': '最终奖励',
    'avg_loss': '平均损失'
  }
  return names[key] || key
}

// 生命周期
onMounted(() => {
  console.log('AutoML Dashboard 已加载')
})
</script>
