<template>
  <div class="bg-white rounded-lg shadow p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">算法选择</h2>
    
    <div class="space-y-4">
      <!-- 算法类型筛选 -->
      <div class="flex flex-wrap gap-2">
        <button 
          v-for="type in algorithmTypes" 
          :key="type.id"
          @click="filterByType(type.id)"
          class="px-3 py-1 text-sm rounded-full border transition-colors"
          :class="selectedType === type.id ? 'bg-blue-100 text-blue-800 border-blue-300' : 'bg-gray-100 text-gray-700 border-gray-300 hover:bg-gray-200'"
        >
          {{ type.name }}
        </button>
      </div>

      <!-- 算法列表 -->
      <div class="space-y-2">
        <div 
          v-for="algorithm in filteredAlgorithms" 
          :key="algorithm.id"
          class="border rounded-lg p-3 cursor-pointer hover:bg-gray-50 transition-colors"
          :class="{ 'border-blue-500 bg-blue-50': selectedAlgorithm === algorithm.id }"
          @click="selectAlgorithm(algorithm.id)"
        >
          <div class="flex items-center justify-between">
            <div>
              <h3 class="font-medium text-gray-900">{{ algorithm.name }}</h3>
              <p class="text-sm text-gray-600 mt-1">
                {{ getAlgorithmDescription(algorithm.id) }}
              </p>
              <div class="flex flex-wrap gap-1 mt-2">
                <span 
                  v-for="tag in getAlgorithmTags(algorithm.id)" 
                  :key="tag"
                  class="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded"
                >
                  {{ tag }}
                </span>
              </div>
            </div>
            <div class="text-sm text-gray-400">
              <svg v-if="selectedAlgorithm === algorithm.id" class="h-5 w-5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <!-- 算法推荐 -->
      <div v-if="selectedAlgorithm" class="border-t pt-4">
        <h3 class="text-sm font-medium text-gray-700 mb-2">算法推荐</h3>
        <div class="bg-blue-50 rounded-md p-3 text-sm text-blue-800">
          <p><strong>适用场景:</strong> {{ getAlgorithmRecommendation(selectedAlgorithm) }}</p>
          <p class="mt-1"><strong>优势:</strong> {{ getAlgorithmAdvantages(selectedAlgorithm) }}</p>
        </div>
      </div>

      <!-- 算法对比 -->
      <div v-if="selectedAlgorithm" class="border-t pt-4">
        <h3 class="text-sm font-medium text-gray-700 mb-2">算法特性对比</h3>
        <div class="overflow-x-auto">
          <table class="min-w-full text-xs">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-2 py-1 text-left font-medium text-gray-500">特性</th>
                <th class="px-2 py-1 text-center font-medium text-gray-500">当前算法</th>
                <th class="px-2 py-1 text-center font-medium text-gray-500">平均水平</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-200">
              <tr v-for="feature in algorithmFeatures" :key="feature.key">
                <td class="px-2 py-1 text-gray-900">{{ feature.name }}</td>
                <td class="px-2 py-1 text-center">
                  <div class="flex justify-center">
                    <div 
                      class="w-16 bg-gray-200 rounded-full h-2"
                      :title="getFeatureScore(selectedAlgorithm, feature.key)"
                    >
                      <div 
                        class="bg-blue-600 h-2 rounded-full"
                        :style="{ width: `${getFeatureScore(selectedAlgorithm, feature.key)}%` }"
                      ></div>
                    </div>
                  </div>
                </td>
                <td class="px-2 py-1 text-center">
                  <div class="flex justify-center">
                    <div 
                      class="w-16 bg-gray-200 rounded-full h-2"
                      title="50%"
                    >
                      <div class="bg-gray-400 h-2 rounded-full w-1/2"></div>
                    </div>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

// Props
const props = defineProps({
  algorithms: {
    type: Array,
    required: true
  },
  selectedAlgorithm: {
    type: String,
    default: ''
  }
})

// Emits
const emit = defineEmits(['update:selectedAlgorithm', 'algorithm-selected'])

// 响应式数据
const selectedType = ref('all')

// 计算属性
const algorithmTypes = computed(() => {
  const types = [
    { id: 'all', name: '全部' },
    { id: 'classification', name: '分类' },
    { id: 'regression', name: '回归' },
    { id: 'clustering', name: '聚类' }
  ]
  return types
})

const filteredAlgorithms = computed(() => {
  if (selectedType.value === 'all') {
    return props.algorithms
  }
  return props.algorithms.filter(alg => {
    const taskType = getAlgorithmTaskType(alg.id)
    return taskType === selectedType.value
  })
})

const algorithmFeatures = computed(() => [
  { key: 'accuracy', name: '准确率' },
  { key: 'speed', name: '训练速度' },
  { key: 'interpretability', name: '可解释性' },
  { key: 'robustness', name: '鲁棒性' }
])

// 方法
const selectAlgorithm = (algorithmId) => {
  emit('update:selectedAlgorithm', algorithmId)
  emit('algorithm-selected', algorithmId)
}

const filterByType = (type) => {
  selectedType.value = type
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

const getAlgorithmTags = (algorithmId) => {
  const tags = {
    'logistic_regression': ['线性', '快速', '可解释'],
    'svm': ['非线性', '高维', '小样本'],
    'knn': ['非参数', '简单', '内存密集'],
    'decision_tree': ['可解释', '非线性', '容易过拟合'],
    'random_forest': ['集成', '鲁棒', '特征重要'],
    'naive_bayes': ['概率', '快速', '文本'],
    'gradient_boosting': ['集成', '高精度', '调参敏感'],
    'linear_regression': ['线性', '快速', '可解释'],
    'svr': ['非线性', '回归', '支持向量'],
    'knn_regressor': ['非参数', '回归', '简单'],
    'decision_tree_regressor': ['可解释', '回归', '非线性'],
    'random_forest_regressor': ['集成', '回归', '鲁棒'],
    'gradient_boosting_regressor': ['集成', '回归', '高精度'],
    'kmeans': ['聚类', '无监督', '简单']
  }
  return tags[algorithmId] || []
}

const getAlgorithmRecommendation = (algorithmId) => {
  const recommendations = {
    'logistic_regression': '适合线性可分的数据，需要快速训练和可解释性',
    'svm': '适合高维数据和小样本，对异常值不敏感',
    'knn': '适合小到中等规模数据，简单直观',
    'decision_tree': '适合需要可解释性的场景，容易理解和调试',
    'random_forest': '适合大多数场景，鲁棒性好，能处理特征缺失',
    'naive_bayes': '适合文本分类和特征独立的场景',
    'gradient_boosting': '适合追求最高精度的场景，但需要调参',
    'linear_regression': '适合线性关系明显的数据，简单快速',
    'svr': '适合非线性回归问题，对异常值不敏感',
    'knn_regressor': '适合局部模式明显的回归问题',
    'decision_tree_regressor': '适合需要可解释性的回归问题',
    'random_forest_regressor': '适合大多数回归场景，鲁棒性好',
    'gradient_boosting_regressor': '适合追求最高精度的回归问题',
    'kmeans': '适合发现数据中的聚类模式'
  }
  return recommendations[algorithmId] || '通用机器学习算法'
}

const getAlgorithmAdvantages = (algorithmId) => {
  const advantages = {
    'logistic_regression': '训练速度快，可解释性强，不易过拟合',
    'svm': '泛化能力强，适合高维数据，内存效率高',
    'knn': '实现简单，对异常值不敏感，无需训练',
    'decision_tree': '可解释性强，能处理混合数据类型',
    'random_forest': '准确率高，能处理特征缺失，不易过拟合',
    'naive_bayes': '训练速度快，适合文本分类，对小样本效果好',
    'gradient_boosting': '准确率通常很高，能处理复杂的非线性关系',
    'linear_regression': '简单直观，训练速度快，可解释性强',
    'svr': '泛化能力强，能处理非线性关系',
    'knn_regressor': '实现简单，无需假设数据分布',
    'decision_tree_regressor': '可解释性强，能处理非线性关系',
    'random_forest_regressor': '准确率高，鲁棒性好，能处理特征缺失',
    'gradient_boosting_regressor': '通常能达到很高的准确率',
    'kmeans': '实现简单，计算效率高，适合大数据集'
  }
  return advantages[algorithmId] || '具有良好的性能表现'
}

const getAlgorithmTaskType = (algorithmId) => {
  if (algorithmId.includes('regressor') || algorithmId === 'linear_regression' || algorithmId === 'svr') {
    return 'regression'
  }
  if (algorithmId === 'kmeans') {
    return 'clustering'
  }
  return 'classification'
}

const getFeatureScore = (algorithmId, feature) => {
  const scores = {
    'logistic_regression': { accuracy: 75, speed: 90, interpretability: 95, robustness: 80 },
    'svm': { accuracy: 85, speed: 70, interpretability: 60, robustness: 90 },
    'knn': { accuracy: 80, speed: 40, interpretability: 70, robustness: 85 },
    'decision_tree': { accuracy: 75, speed: 85, interpretability: 90, robustness: 65 },
    'random_forest': { accuracy: 90, speed: 75, interpretability: 70, robustness: 95 },
    'naive_bayes': { accuracy: 70, speed: 95, interpretability: 80, robustness: 75 },
    'gradient_boosting': { accuracy: 95, speed: 60, interpretability: 50, robustness: 85 },
    'linear_regression': { accuracy: 70, speed: 95, interpretability: 95, robustness: 80 },
    'svr': { accuracy: 85, speed: 65, interpretability: 55, robustness: 90 },
    'knn_regressor': { accuracy: 75, speed: 40, interpretability: 70, robustness: 85 },
    'decision_tree_regressor': { accuracy: 80, speed: 85, interpretability: 90, robustness: 70 },
    'random_forest_regressor': { accuracy: 90, speed: 75, interpretability: 70, robustness: 95 },
    'gradient_boosting_regressor': { accuracy: 95, speed: 60, interpretability: 50, robustness: 85 },
    'kmeans': { accuracy: 70, speed: 85, interpretability: 75, robustness: 80 }
  }
  return scores[algorithmId]?.[feature] || 50
}
</script>