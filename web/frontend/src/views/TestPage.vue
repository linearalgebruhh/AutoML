<template>
  <div class="min-h-screen bg-gray-100 p-8">
    <div class="max-w-4xl mx-auto">
      <h1 class="text-3xl font-bold text-gray-900 mb-8">AutoML 测试页面</h1>
      
      <!-- 状态显示 -->
      <div class="bg-white rounded-lg shadow p-6 mb-6">
        <h2 class="text-xl font-semibold mb-4">系统状态</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="p-4 bg-blue-50 rounded-lg">
            <h3 class="font-medium text-blue-900">前端状态</h3>
            <p class="text-blue-700">✅ Vue 3 应用正常运行</p>
          </div>
          <div class="p-4 bg-green-50 rounded-lg">
            <h3 class="font-medium text-green-900">Tailwind CSS</h3>
            <p class="text-green-700">✅ 样式系统正常工作</p>
          </div>
        </div>
      </div>

      <!-- 数据集测试 -->
      <div class="bg-white rounded-lg shadow p-6 mb-6">
        <h2 class="text-xl font-semibold mb-4">数据集测试</h2>
        <div class="space-y-4">
          <button 
            @click="loadTestDatasets"
            class="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
          >
            加载测试数据集
          </button>
          
          <div v-if="datasets.length > 0" class="space-y-2">
            <h3 class="font-medium">可用数据集:</h3>
            <div 
              v-for="dataset in datasets" 
              :key="dataset.id"
              class="p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
              @click="selectDataset(dataset.id)"
            >
              <div class="font-medium">{{ dataset.name }}</div>
              <div class="text-sm text-gray-600">{{ dataset.shape[0] }} 样本 × {{ dataset.shape[1] }} 特征</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 算法测试 -->
      <div class="bg-white rounded-lg shadow p-6 mb-6">
        <h2 class="text-xl font-semibold mb-4">算法测试</h2>
        <div class="space-y-4">
          <button 
            @click="showAlgorithms"
            class="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors"
          >
            显示可用算法
          </button>
          
          <div v-if="algorithms.length > 0" class="space-y-2">
            <h3 class="font-medium">可用算法:</h3>
            <div 
              v-for="algorithm in algorithms" 
              :key="algorithm.id"
              class="p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
              @click="selectAlgorithm(algorithm.id)"
            >
              <div class="font-medium">{{ algorithm.name }}</div>
              <div class="text-sm text-gray-600">{{ algorithm.id }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 当前选择 -->
      <div class="bg-white rounded-lg shadow p-6">
        <h2 class="text-xl font-semibold mb-4">当前选择</h2>
        <div class="space-y-2">
          <p><strong>数据集:</strong> {{ selectedDataset || '未选择' }}</p>
          <p><strong>算法:</strong> {{ selectedAlgorithm || '未选择' }}</p>
          <p><strong>状态:</strong> {{ status }}</p>
        </div>
        
        <div class="mt-4">
          <button 
            @click="startTestTraining"
            :disabled="!selectedDataset || !selectedAlgorithm"
            class="px-6 py-3 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            开始测试训练
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

// 响应式数据
const datasets = ref([])
const algorithms = ref([])
const selectedDataset = ref('')
const selectedAlgorithm = ref('')
const status = ref('就绪')

// 方法
const loadTestDatasets = () => {
  // 模拟数据集
  datasets.value = [
    {
      id: 'iris',
      name: 'Iris 鸢尾花数据集',
      shape: [150, 5],
      task_type: 'classification'
    },
    {
      id: 'poem',
      name: 'Poem 诗歌数据集', 
      shape: [835, 3],
      task_type: 'text_classification'
    }
  ]
  status.value = '数据集已加载'
}

const showAlgorithms = () => {
  // 模拟算法
  algorithms.value = [
    { id: 'logistic_regression', name: '逻辑回归' },
    { id: 'svm', name: '支持向量机' },
    { id: 'random_forest', name: '随机森林' },
    { id: 'knn', name: 'K近邻' }
  ]
  status.value = '算法已加载'
}

const selectDataset = (id) => {
  selectedDataset.value = id
  status.value = `已选择数据集: ${id}`
}

const selectAlgorithm = (id) => {
  selectedAlgorithm.value = id
  status.value = `已选择算法: ${id}`
}

const startTestTraining = () => {
  status.value = '训练中...'
  
  // 模拟训练过程
  setTimeout(() => {
    status.value = '训练完成！'
  }, 2000)
}

// 生命周期
onMounted(() => {
  console.log('测试页面已加载')
})
</script>
