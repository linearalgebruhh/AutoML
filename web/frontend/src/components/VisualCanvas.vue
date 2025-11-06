<template>
  <div class="h-full flex flex-col">
    <!-- 可视化控制栏 -->
    <div class="bg-white border-b px-6 py-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-4">
          <h2 class="text-lg font-semibold text-gray-900">结果分析</h2>
          <div v-if="trainingStatus" class="flex items-center space-x-2">
            <span 
              class="px-2 py-1 text-xs font-medium rounded-full"
              :class="getStatusClass(trainingStatus)"
            >
              {{ getStatusText(trainingStatus) }}
            </span>
          </div>
        </div>
        
        <!-- 图表类型选择 -->
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">图表类型:</label>
          <select 
            v-model="selectedChartType" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm"
          >
            <option value="scatter">散点图</option>
            <option value="confusion_matrix">混淆矩阵</option>
            <option value="decision_boundary">决策边界</option>
            <option value="learning_curve">学习曲线</option>
            <option value="roc">ROC曲线</option>
            <option value="feature_importance">特征重要性</option>
            <option value="clustering">聚类可视化</option>
            <option value="regression_plot">回归图</option>
          </select>
        </div>
      </div>
    </div>

    <!-- 可视化内容区域 -->
    <div class="flex-1 p-6">
      <!-- 训练中状态 -->
      <div v-if="trainingStatus === 'training'" class="flex items-center justify-center h-full">
        <div class="text-center">
          <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p class="text-gray-600">正在训练模型...</p>
        </div>
      </div>

      <!-- 等待训练状态 -->
      <div v-else-if="!trainingStatus || trainingStatus === 'pending'" class="flex items-center justify-center h-full">
        <div class="text-center text-gray-500">
          <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          <p class="text-lg font-medium">选择数据集和算法开始训练</p>
          <p class="text-sm">训练完成后将显示可视化结果</p>
        </div>
      </div>

      <!-- 训练完成但无数据 -->
      <div v-else-if="trainingStatus === 'completed' && (!visualizationData || Object.keys(visualizationData).length === 0) && (!metrics || Object.keys(metrics).length === 0)" class="flex items-center justify-center h-full">
        <div class="text-center text-gray-500">
          <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <p class="text-lg font-medium">训练完成，但暂无结果数据</p>
          <p class="text-sm mt-2">可能的原因：</p>
          <ul class="text-xs text-gray-400 mt-2 list-disc list-inside">
            <li>后端未返回可视化数据</li>
            <li>数据格式不正确</li>
            <li>请检查浏览器控制台的错误信息</li>
          </ul>
        </div>
      </div>

      <!-- 训练完成 - 显示指标和图表 -->
      <div v-else-if="trainingStatus === 'completed'" class="h-full flex flex-col overflow-auto">
        <!-- 调试信息（开发模式） -->
        <div class="mb-2 p-2 bg-yellow-50 text-xs text-gray-600 rounded" v-if="false">
          <p>训练状态: {{ trainingStatus }}</p>
          <p>可视化数据键: {{ visualizationData ? Object.keys(visualizationData).join(', ') : '无' }}</p>
          <p>混淆矩阵存在: {{ visualizationData?.confusion_matrix ? '是' : '否' }}</p>
          <p>ROC曲线存在: {{ visualizationData?.roc_curve ? '是' : '否' }}</p>
        </div>
        
        <!-- 训练历史 - 放在模型性能指标上面 -->
        <div v-if="visualizationData?.training_history" class="mb-6">
          <TrainingHistory :data="visualizationData.training_history" />
        </div>
        
        <!-- 模型性能指标 -->
        <div v-if="metrics" class="mb-6">
          <h3 class="text-lg font-semibold text-gray-900 mb-4">模型性能指标</h3>
          
          <!-- 主要指标 -->
          <div class="grid grid-cols-4 gap-6 mb-6">
            <div 
              v-for="(value, key) in getMainMetrics()" 
              :key="key"
              class="bg-white rounded-full shadow-lg p-6 text-center flex flex-col items-center justify-center aspect-square"
              :class="getMetricBorderClass(key)"
            >
              <div class="text-3xl font-bold mb-2" :class="getMetricColorClass(key)">
                {{ formatMetric(value) }}
              </div>
              <div class="text-sm font-medium text-gray-700">{{ formatMetricName(key) }}</div>
            </div>
          </div>

          <!-- 详细指标表格 -->
          <div class="bg-white rounded-lg shadow">
            <div class="px-6 py-4 border-b border-gray-200">
              <h4 class="text-md font-medium text-gray-900">详细性能指标</h4>
            </div>
            <div class="p-6">
              <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div 
                  v-for="(value, key) in getAllMetrics()" 
                  :key="key"
                  class="bg-gray-50 rounded-lg p-5 border-l-4"
                  :class="getMetricBorderClass(key)"
                >
                  <div class="flex items-center justify-between mb-3">
                    <h5 class="text-lg font-semibold text-gray-900">{{ formatMetricName(key) }}</h5>
                    <span 
                      class="px-3 py-1 text-sm font-medium rounded-full"
                      :class="getMetricStatusClass(key, value)"
                    >
                      {{ getMetricStatus(key, value) }}
                    </span>
                  </div>
                  <div class="text-2xl font-bold mb-4" :class="getMetricColorClass(key)">
                    {{ formatMetric(value) }}
                  </div>
                  <p class="text-sm text-gray-600 leading-relaxed">
                    {{ getMetricDescription(key) }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部：图表可视化 -->
        <div class="flex-1 bg-white rounded-lg shadow min-h-0 flex flex-col">
          <div class="p-6 flex-1 flex flex-col min-h-0">
            <div class="flex items-center justify-between mb-4">
              <h3 class="text-lg font-semibold text-gray-900">可视化图表</h3>
              <div class="flex items-center space-x-2">
                <label class="text-sm font-medium text-gray-700">图表类型:</label>
                <select 
                  v-model="selectedChartType" 
                  class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  @change="onChartTypeChange"
                >
                  <option value="scatter">散点图</option>
                  <option value="confusion_matrix">混淆矩阵</option>
                  <option value="decision_boundary">决策边界</option>
                  <option value="learning_curve">学习曲线</option>
                  <option value="roc">ROC曲线</option>
                  <option value="feature_importance">特征重要性</option>
                  <option value="clustering">聚类可视化</option>
                  <option value="regression_plot">回归图</option>
                </select>
              </div>
            </div>
            
            <div class="flex-1 min-h-0" style="min-height: 400px;">
              <!-- 散点图 -->
              <template v-if="selectedChartType === 'scatter'">
                <div v-if="visualizationData?.scatter" class="h-full">
                <ScatterChart :data="visualizationData.scatter" />
              </div>
                <div v-else class="h-full flex items-center justify-center text-gray-500">
                  <p>散点图数据不可用</p>
                </div>
              </template>

              <!-- 混淆矩阵 -->
              <template v-else-if="selectedChartType === 'confusion_matrix'">
                <div v-if="visualizationData && visualizationData.confusion_matrix" class="h-full w-full">
                  <ConfusionMatrix 
                    :key="`confusion-matrix-${selectedChartType}-${JSON.stringify(visualizationData.confusion_matrix).slice(0, 50)}`" 
                    :data="visualizationData.confusion_matrix" 
                  />
                </div>
                <div v-else class="h-full flex items-center justify-center">
                  <div class="text-center text-gray-500">
                    <p class="text-sm font-medium">混淆矩阵数据不可用</p>
                    <p class="text-xs text-gray-400 mt-2">
                      可视化数据: {{ visualizationData ? Object.keys(visualizationData).join(', ') || '无' : '无' }}
                    </p>
                    <p class="text-xs text-gray-400 mt-1" v-if="visualizationData && visualizationData.confusion_matrix === undefined">
                      原因: confusion_matrix 键不存在
                    </p>
                    <p class="text-xs text-gray-400 mt-1" v-if="!visualizationData || Object.keys(visualizationData || {}).length === 0">
                      原因: 可视化数据为空
                    </p>
                    <p class="text-xs text-blue-500 mt-2 cursor-pointer" @click="forceRefresh">点击刷新</p>
                  </div>
              </div>
              </template>

              <!-- 回归图 -->
              <div v-else-if="selectedChartType === 'regression_plot' && visualizationData?.regression_plot" class="h-full">
                <RegressionPlot :data="visualizationData.regression_plot" />
              </div>

              <!-- 聚类可视化 -->
              <div v-else-if="selectedChartType === 'clustering' && visualizationData?.clustering" class="h-full">
                <ClusteringVisual :data="visualizationData.clustering" />
              </div>

              <!-- 决策边界 -->
              <div v-else-if="selectedChartType === 'decision_boundary' && visualizationData?.decision_boundary" class="h-full">
                <DecisionBoundary :data="visualizationData.decision_boundary" />
              </div>

              <!-- 学习曲线 -->
              <div v-else-if="selectedChartType === 'learning_curve' && visualizationData?.learning_curve" class="h-full">
                <LearningCurve :data="visualizationData.learning_curve" />
              </div>

              <!-- ROC曲线 -->
              <template v-else-if="selectedChartType === 'roc'">
                <div v-if="visualizationData && visualizationData.roc_curve" class="h-full w-full">
                  <ROCCurve 
                    :key="`roc-${selectedChartType}-${JSON.stringify(visualizationData.roc_curve).slice(0, 50)}`" 
                    :data="visualizationData.roc_curve" 
                  />
                </div>
                <div v-else class="h-full flex items-center justify-center">
                <div class="text-center text-gray-500">
                    <p class="text-sm font-medium">ROC曲线数据不可用</p>
                    <p class="text-xs text-gray-400 mt-2">可视化数据: {{ visualizationData ? Object.keys(visualizationData).join(', ') || '无' : '无' }}</p>
                    <p class="text-xs text-gray-400 mt-1">仅二分类任务支持ROC曲线</p>
                    <p class="text-xs text-blue-500 mt-2 cursor-pointer" @click="forceRefresh">点击刷新</p>
                  </div>
                </div>
              </template>

              <!-- 特征重要性 -->
              <div v-else-if="selectedChartType === 'feature_importance' && visualizationData?.feature_importance" class="h-full">
                <FeatureImportance :data="visualizationData.feature_importance" />
              </div>

              <!-- 无数据提示 -->
              <div v-else class="h-full flex items-center justify-center">
                <div class="text-center text-gray-500">
                  <svg class="mx-auto h-16 w-16 text-gray-300 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  <p class="text-lg font-medium">暂无可视化数据</p>
                  <p class="text-sm">该图表类型暂无数据</p>
                  <div class="mt-4 text-xs text-gray-400">
                    <p>当前选择: {{ selectedChartType }}</p>
                    <p v-if="visualizationData">可用图表: {{ Object.keys(visualizationData).join(', ') || '无' }}</p>
                  </div>
                </div>
              </div>
            </div>
            </div>
          </div>
        </div>

      <!-- 训练失败 -->
      <div v-else-if="trainingStatus === 'failed'" class="flex items-center justify-center h-full">
        <div class="text-center text-red-500 max-w-2xl mx-auto p-6 bg-red-50 rounded-lg border border-red-200">
          <svg class="mx-auto h-16 w-16 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p class="text-lg font-medium mb-2">训练失败</p>
          <p class="text-sm text-gray-600 mb-4" v-if="trainingMessage">{{ trainingMessage }}</p>
          <div v-if="trainingLogs && trainingLogs.length > 0" class="mt-4 text-left">
            <p class="text-xs font-semibold text-gray-700 mb-2">错误日志：</p>
            <div class="bg-white rounded p-3 max-h-48 overflow-y-auto text-xs text-gray-600 font-mono">
              <div v-for="(log, index) in trainingLogs" :key="index" class="mb-1">
                {{ log }}
              </div>
            </div>
          </div>
          <p class="text-sm mt-4 text-gray-500">请检查参数设置后重试，或查看浏览器控制台获取更多信息</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import TrainingHistory from './charts/TrainingHistory.vue'
import ScatterChart from './charts/ScatterChart.vue'
import ConfusionMatrix from './charts/ConfusionMatrix.vue'
import RegressionPlot from './charts/RegressionPlot.vue'
import ClusteringVisual from './charts/ClusteringVisual.vue'
import DecisionBoundary from './charts/DecisionBoundary.vue'
import ROCCurve from './charts/ROCCurve.vue'
import FeatureImportance from './charts/FeatureImportance.vue'
import LearningCurve from './charts/LearningCurve.vue'

// Props
const props = defineProps({
  visualizationData: {
    type: Object,
    default: () => ({})
  },
  trainingStatus: {
    type: String,
    default: null
  },
  metrics: {
    type: Object,
    default: null
  },
  dataset: {
    type: Object,
    default: null
  },
  algorithm: {
    type: String,
    default: ''
  },
  trainingMessage: {
    type: String,
    default: null
  },
  trainingLogs: {
    type: Array,
    default: () => []
  }
})

// 响应式数据
const selectedChartType = ref('scatter')

// 图表类型改变时记录
const onChartTypeChange = () => {
  console.log('[VisualCanvas] 图表类型改变为:', selectedChartType.value)
  console.log('[VisualCanvas] 当前可视化数据:', props.visualizationData)
  if (selectedChartType.value === 'confusion_matrix') {
    console.log('[VisualCanvas] 混淆矩阵数据:', props.visualizationData?.confusion_matrix)
  }
  if (selectedChartType.value === 'roc') {
    console.log('[VisualCanvas] ROC曲线数据:', props.visualizationData?.roc_curve)
  }
}

// 强制刷新
const forceRefresh = () => {
  console.log('[VisualCanvas] 强制刷新')
  selectedChartType.value = 'scatter'
  nextTick(() => {
    selectedChartType.value = 'confusion_matrix'
  })
}

// 计算属性
const hasVisualizationData = computed(() => {
  if (!props.visualizationData) {
    console.log('[VisualCanvas] 无可视化数据')
    return false
  }
  
  const chartType = selectedChartType.value
  const hasData = props.visualizationData[chartType] !== undefined
  console.log(`[VisualCanvas] 图表类型: ${chartType}, 有数据: ${hasData}`, props.visualizationData)
  return hasData
})

// 监听可视化数据变化
watch(() => props.visualizationData, (newData) => {
  console.log('[VisualCanvas] 📊 可视化数据更新:', newData)
  console.log('[VisualCanvas] 当前图表类型:', selectedChartType.value)
  if (newData) {
    console.log('[VisualCanvas] 可用图表类型:', Object.keys(newData))
    console.log('[VisualCanvas] 混淆矩阵存在?:', !!newData.confusion_matrix)
    console.log('[VisualCanvas] ROC曲线存在?:', !!newData.roc_curve)
    if (newData.confusion_matrix) {
      console.log('[VisualCanvas] 混淆矩阵数据:', newData.confusion_matrix)
    }
  } else {
    console.warn('[VisualCanvas] ⚠️ 可视化数据为空或未定义')
  }
}, { deep: true, immediate: true })

// 方法
const getStatusClass = (status) => {
  const classes = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'training': 'bg-blue-100 text-blue-800',
    'completed': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const getStatusText = (status) => {
  const texts = {
    'pending': '等待中',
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
    'rmse': '均方根误差',
    'r2_score': '决定系数',
    'mae': '平均绝对误差',
    'silhouette_score': '轮廓系数',
    'adjusted_rand_score': '调整兰德指数',
    'homogeneity_score': '同质性',
    'completeness_score': '完整性',
    'v_measure_score': 'V度量',
    'calinski_harabasz_score': 'Calinski-Harabasz指数',
    'davies_bouldin_score': 'Davies-Bouldin指数',
    'total_rewards': '总奖励',
    'avg_reward': '平均奖励',
    'final_reward': '最终奖励',
    'avg_loss': '平均损失'
  }
  return names[key] || key
}

// 获取主要指标（显示在顶部卡片中）
const getMainMetrics = () => {
  if (!props.metrics) return {}
  
  const mainKeys = ['accuracy', 'precision', 'recall', 'f1_score', 'r2_score', 'mse', 'mae', 'silhouette_score']
  const mainMetrics = {}
  
  for (const key of mainKeys) {
    if (props.metrics[key] !== undefined) {
      mainMetrics[key] = props.metrics[key]
    }
  }
  
  return mainMetrics
}

// 获取所有指标
const getAllMetrics = () => {
  if (!props.metrics) return {}
  
  // 过滤掉 confusion_matrix 对象和 roc_auc，避免显示嵌套的性能指标
  const filtered = {}
  for (const key in props.metrics) {
    if (key === 'confusion_matrix' && typeof props.metrics[key] === 'object') {
      // 跳过 confusion_matrix 对象，不显示其中的 true_positive, false_negative 等指标
      continue
    }
    if (key === 'roc_auc') {
      // 跳过 roc_auc，因为ROC曲线图表中已显示AUC值
      continue
    }
    filtered[key] = props.metrics[key]
  }
  
  return filtered
}

// 获取指标描述
const getMetricDescription = (key) => {
  const descriptions = {
    'accuracy': '正确预测的样本占总样本的比例',
    'precision': '预测为正类中实际为正类的比例',
    'recall': '实际为正类中被正确预测的比例',
    'f1_score': '精确率和召回率的调和平均数',
    'mse': '预测值与真实值差的平方的平均值',
    'rmse': '均方误差的平方根',
    'r2_score': '模型解释的方差比例，越接近1越好',
    'mae': '预测值与真实值差的绝对值的平均值',
    'silhouette_score': '聚类质量指标，范围[-1,1]，越高越好',
    'adjusted_rand_score': '聚类与真实标签的相似度',
    'homogeneity_score': '每个聚类只包含单一类别样本的程度',
    'completeness_score': '每个类别样本被分配到同一聚类的程度',
    'v_measure_score': '同质性和完整性的调和平均数',
    'calinski_harabasz_score': '聚类间方差与聚类内方差的比值',
    'davies_bouldin_score': '聚类内距离与聚类间距离的比值',
    'total_rewards': '强化学习中的累计奖励',
    'avg_reward': '平均每轮奖励',
    'final_reward': '最后一轮的奖励',
    'avg_loss': '平均损失值'
  }
  return descriptions[key] || '性能指标'
}

// 获取指标边框颜色
const getMetricBorderClass = (key) => {
  const classes = {
    'accuracy': 'border-green-500',
    'precision': 'border-blue-500',
    'recall': 'border-purple-500',
    'f1_score': 'border-orange-500',
    'r2_score': 'border-green-500',
    'mse': 'border-red-500',
    'rmse': 'border-red-500',
    'mae': 'border-red-500',
    'silhouette_score': 'border-indigo-500'
  }
  return classes[key] || 'border-gray-500'
}

// 获取指标文字颜色
const getMetricColorClass = (key) => {
  const classes = {
    'accuracy': 'text-green-600',
    'precision': 'text-blue-600',
    'recall': 'text-purple-600',
    'f1_score': 'text-orange-600',
    'r2_score': 'text-green-600',
    'mse': 'text-red-600',
    'rmse': 'text-red-600',
    'mae': 'text-red-600',
    'silhouette_score': 'text-indigo-600'
  }
  return classes[key] || 'text-gray-600'
}

// 获取指标状态
const getMetricStatus = (key, value) => {
  if (typeof value !== 'number') return '未知'
  
  // 分类指标
  if (['accuracy', 'precision', 'recall', 'f1_score'].includes(key)) {
    if (value >= 0.9) return '优秀'
    if (value >= 0.8) return '良好'
    if (value >= 0.7) return '一般'
    return '较差'
  }
  
  // 回归指标
  if (key === 'r2_score') {
    if (value >= 0.9) return '优秀'
    if (value >= 0.8) return '良好'
    if (value >= 0.7) return '一般'
    return '较差'
  }
  
  // 误差指标（越小越好）
  if (['mse', 'rmse', 'mae'].includes(key)) {
    if (value <= 0.1) return '优秀'
    if (value <= 0.5) return '良好'
    if (value <= 1.0) return '一般'
    return '较差'
  }
  
  // 聚类指标
  if (key === 'silhouette_score') {
    if (value >= 0.7) return '优秀'
    if (value >= 0.5) return '良好'
    if (value >= 0.3) return '一般'
    return '较差'
  }
  
  return '正常'
}

// 获取指标状态样式
const getMetricStatusClass = (key, value) => {
  const status = getMetricStatus(key, value)
  
  const classes = {
    '优秀': 'bg-green-100 text-green-800',
    '良好': 'bg-blue-100 text-blue-800',
    '一般': 'bg-yellow-100 text-yellow-800',
    '较差': 'bg-red-100 text-red-800',
    '正常': 'bg-gray-100 text-gray-800',
    '未知': 'bg-gray-100 text-gray-800'
  }
  
  return classes[status] || 'bg-gray-100 text-gray-800'
}
</script>