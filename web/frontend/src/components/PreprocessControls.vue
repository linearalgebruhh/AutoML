<template>
  <div class="bg-white rounded-lg shadow p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">数据预处理</h2>
    
    <div class="space-y-6">
      <!-- 特征选择 -->
      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">选择特征</h3>
        <div class="space-y-2 max-h-32 overflow-y-auto border rounded-md p-3">
          <label 
            v-for="feature in availableFeatures" 
            :key="feature"
            class="flex items-center"
          >
            <input 
              type="checkbox" 
              :value="feature"
              v-model="selectedFeatures"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">{{ feature }}</span>
          </label>
        </div>
        <p class="text-xs text-gray-500 mt-1">已选择 {{ selectedFeatures.length }} 个特征</p>
      </div>

      <!-- 目标变量选择 -->
      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">目标变量</h3>
        <select 
          v-model="selectedLabel"
          @change="emitUpdate"
          class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">请选择目标变量</option>
          <option 
            v-for="feature in availableFeatures" 
            :key="feature"
            :value="feature"
          >
            {{ feature }}
          </option>
        </select>
      </div>

      <!-- 预处理选项 -->
      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">预处理选项</h3>
        <div class="space-y-2">
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="preprocessOptions.standardize"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">特征标准化</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="preprocessOptions.handleMissing"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">处理缺失值</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="preprocessOptions.removeOutliers"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">移除异常值</span>
          </label>

          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="preprocessOptions.normalize"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">特征归一化</span>
          </label>

          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="preprocessOptions.encodeCategorical"
              @change="emitUpdate"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">编码分类变量</span>
          </label>
        </div>
      </div>

      <!-- 数据预览 -->
      <div v-if="selectedFeatures.length > 0">
        <h3 class="text-sm font-medium text-gray-700 mb-3">数据概览</h3>
        <div class="bg-gray-50 rounded-md p-3 text-sm text-gray-600 space-y-1">
          <p>已选择 {{ selectedFeatures.length }} 个特征</p>
          <p v-if="selectedLabel">目标变量: {{ selectedLabel }}</p>
          <p>数据集: {{ dataset.shape[0] }} 样本 × {{ dataset.shape[1] }} 特征</p>
          <p>任务类型: {{ getTaskTypeLabel(dataset.task_type) }}</p>
          
          <!-- 预处理选项摘要 -->
          <div class="mt-2 pt-2 border-t border-gray-200">
            <p class="font-medium">预处理选项:</p>
            <div class="flex flex-wrap gap-1 mt-1">
              <span 
                v-for="(enabled, option) in enabledOptions" 
                :key="option"
                class="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded"
              >
                {{ getOptionLabel(option) }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

// Props
const props = defineProps({
  dataset: {
    type: Object,
    required: true
  },
  selectedFeatures: {
    type: Array,
    required: true
  },
  selectedLabel: {
    type: String,
    required: true
  },
  preprocessOptions: {
    type: Object,
    required: true
  }
})

// Emits
const emit = defineEmits(['update:selectedFeatures', 'update:selectedLabel', 'update:preprocessOptions'])

// 响应式数据
const selectedFeatures = ref([...props.selectedFeatures])
const selectedLabel = ref(props.selectedLabel)
const preprocessOptions = ref({ ...props.preprocessOptions })

// 计算属性
const availableFeatures = computed(() => {
  return props.dataset.features || []
})

const enabledOptions = computed(() => {
  const enabled = []
  for (const [key, value] of Object.entries(preprocessOptions.value)) {
    if (value) {
      enabled.push(key)
    }
  }
  return enabled
})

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

const getOptionLabel = (option) => {
  const labels = {
    'standardize': '标准化',
    'handleMissing': '处理缺失值',
    'removeOutliers': '移除异常值',
    'normalize': '归一化',
    'encodeCategorical': '编码分类变量'
  }
  return labels[option] || option
}

const emitUpdate = () => {
  emit('update:selectedFeatures', selectedFeatures.value)
  emit('update:selectedLabel', selectedLabel.value)
  emit('update:preprocessOptions', preprocessOptions.value)
}

// 监听props变化
watch(() => props.selectedFeatures, (newVal) => {
  selectedFeatures.value = [...newVal]
}, { deep: true })

watch(() => props.selectedLabel, (newVal) => {
  selectedLabel.value = newVal
})

watch(() => props.preprocessOptions, (newVal) => {
  preprocessOptions.value = { ...newVal }
}, { deep: true })
</script>