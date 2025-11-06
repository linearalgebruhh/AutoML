<template>
  <div class="hyperparam-editor">
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-lg font-medium text-gray-900">超参数设置</h3>
      <div class="flex items-center space-x-2">
        <button 
          @click="toggleAdvanced"
          class="text-sm text-blue-600 hover:text-blue-800"
        >
          {{ showAdvanced ? '隐藏高级' : '显示高级' }}
        </button>
        <button 
          @click="togglePresets"
          class="text-sm text-gray-600 hover:text-gray-800"
        >
          预设
        </button>
      </div>
    </div>
    
    <!-- 预设选择 -->
    <div v-if="showPresets" class="mb-4 p-4 bg-gray-50 rounded-lg">
      <h4 class="text-sm font-medium text-gray-700 mb-2">快速预设</h4>
      <div class="grid grid-cols-2 gap-2">
        <button 
          v-for="preset in getPresets()" 
          :key="preset.name"
          @click.stop="applyPreset(preset)"
          type="button"
          class="px-3 py-2 text-sm border border-gray-300 rounded-md hover:bg-blue-50 hover:border-blue-400 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
        >
          {{ preset.name }}
        </button>
      </div>
    </div>
    
    <div v-if="Object.keys(hyperparams).length === 0" class="text-gray-500 text-center py-8">
      <svg class="mx-auto h-12 w-12 text-gray-300 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <p class="text-sm">该算法无需设置超参数</p>
    </div>
    
    <div v-else class="space-y-6">
      <!-- 基础参数 -->
      <div v-if="hasBasicParams" class="space-y-4">
        <h4 class="text-md font-medium text-gray-800 border-b pb-2">基础参数</h4>
        <div 
          v-for="(paramConfig, paramName) in getBasicParams()" 
          :key="paramName"
          class="space-y-2"
        >
          <div class="flex items-center justify-between">
            <label class="block text-sm font-medium text-gray-700">
              {{ formatParamName(paramName) }}
              <span class="text-gray-500 text-xs ml-1">
                ({{ paramConfig.type }})
              </span>
            </label>
            <span v-if="getParamDescription(paramName)" class="text-xs text-gray-500">
              {{ getParamDescription(paramName) }}
            </span>
          </div>
          
          <!-- 整数类型 -->
          <div class="relative">
            <input 
              v-if="paramConfig.type === 'int'"
              type="number"
              :min="paramConfig.min"
              :max="paramConfig.max"
              :value="currentValues[paramName] ?? paramConfig.default"
              @input="updateParam(paramName, $event.target.value !== '' ? parseInt($event.target.value) : paramConfig.default)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              :class="{ 'border-red-300': !isValidValue(paramName, currentValues[paramName]) }"
            >
            
            <!-- 浮点数类型 -->
            <input 
              v-else-if="paramConfig.type === 'float'"
              type="number"
              :min="paramConfig.min"
              :max="paramConfig.max"
              :step="paramConfig.step || 0.01"
              :value="currentValues[paramName] ?? paramConfig.default"
              @input="updateParam(paramName, parseFloat($event.target.value) || paramConfig.default)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              :class="{ 'border-red-300': !isValidValue(paramName, currentValues[paramName]) }"
            >
            
            <!-- 字符串选择类型 -->
            <select 
              v-else-if="(paramConfig.type === 'str' || paramConfig.type === 'select') && paramConfig.options"
              :value="currentValues[paramName] ?? paramConfig.default"
              @change="updateParam(paramName, $event.target.value)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option 
                v-for="option in getSelectOptions(paramConfig.options)" 
                :key="getOptionValue(option)" 
                :value="getOptionValue(option)"
              >
                {{ getOptionLabel(option) }}
              </option>
            </select>
            
            <!-- 布尔类型 -->
            <div v-else-if="paramConfig.type === 'bool' || paramConfig.type === 'boolean'" class="flex items-center space-x-3">
              <label class="flex items-center cursor-pointer">
                <input 
                  type="checkbox"
                  :checked="currentValues[paramName] ?? paramConfig.default"
                  @change="updateParam(paramName, $event.target.checked)"
                  class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                >
                <span class="ml-2 text-sm text-gray-700">
                  {{ (currentValues[paramName] ?? paramConfig.default) ? '启用' : '禁用' }}
                </span>
              </label>
            </div>
            
            <!-- 范围滑块 -->
            <div v-else-if="paramConfig.type === 'range'" class="space-y-2">
              <div class="flex items-center justify-between text-sm text-gray-600">
                <span>{{ paramConfig.min }}</span>
                <span class="font-medium">{{ currentValues[paramName] ?? paramConfig.default }}</span>
                <span>{{ paramConfig.max }}</span>
              </div>
              <input 
                type="range"
                :min="paramConfig.min"
                :max="paramConfig.max"
                :step="paramConfig.step || 1"
                :value="currentValues[paramName] || paramConfig.default"
                @input="updateParam(paramName, parseFloat($event.target.value))"
                class="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              >
            </div>
            
            <!-- 验证错误提示 -->
            <div v-if="!isValidValue(paramName, currentValues[paramName])" class="mt-1 text-xs text-red-600">
              值超出允许范围
            </div>
          </div>
          
          <!-- 参数说明和范围 -->
          <div class="flex items-center justify-between text-xs text-gray-500">
            <span>默认值: {{ paramConfig.default }}</span>
            <span v-if="paramConfig.min !== undefined && paramConfig.max !== undefined">
              范围: {{ paramConfig.min }} - {{ paramConfig.max }}
            </span>
          </div>
        </div>
      </div>
      
      <!-- 高级参数 -->
      <div v-if="showAdvanced && hasAdvancedParams" class="space-y-4">
        <h4 class="text-md font-medium text-gray-800 border-b pb-2">高级参数</h4>
        <div 
          v-for="(paramConfig, paramName) in getAdvancedParams()" 
          :key="paramName"
          class="space-y-2"
        >
          <div class="flex items-center justify-between">
            <label class="block text-sm font-medium text-gray-700">
              {{ formatParamName(paramName) }}
              <span class="text-gray-500 text-xs ml-1">
                ({{ paramConfig.type }})
              </span>
            </label>
            <span v-if="getParamDescription(paramName)" class="text-xs text-gray-500">
              {{ getParamDescription(paramName) }}
            </span>
          </div>
          
          <!-- 高级参数输入控件（复用基础参数的输入逻辑） -->
          <div class="relative">
            <input 
              v-if="paramConfig.type === 'int'"
              type="number"
              :min="paramConfig.min"
              :max="paramConfig.max"
              :value="currentValues[paramName] ?? paramConfig.default"
              @input="updateParam(paramName, $event.target.value !== '' ? parseInt($event.target.value) : paramConfig.default)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              :class="{ 'border-red-300': !isValidValue(paramName, currentValues[paramName]) }"
            >
            
            <input 
              v-else-if="paramConfig.type === 'float'"
              type="number"
              :min="paramConfig.min"
              :max="paramConfig.max"
              :step="paramConfig.step || 0.01"
              :value="currentValues[paramName] ?? paramConfig.default"
              @input="updateParam(paramName, parseFloat($event.target.value) || paramConfig.default)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              :class="{ 'border-red-300': !isValidValue(paramName, currentValues[paramName]) }"
            >
            
            <select 
              v-else-if="(paramConfig.type === 'str' || paramConfig.type === 'select') && paramConfig.options"
              :value="currentValues[paramName] ?? paramConfig.default"
              @change="updateParam(paramName, $event.target.value)"
              class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option 
                v-for="option in getSelectOptions(paramConfig.options)" 
                :key="getOptionValue(option)" 
                :value="getOptionValue(option)"
              >
                {{ getOptionLabel(option) }}
              </option>
            </select>
            
            <div v-else-if="paramConfig.type === 'bool' || paramConfig.type === 'boolean'" class="flex items-center space-x-3">
              <label class="flex items-center cursor-pointer">
                <input 
                  type="checkbox"
                  :checked="currentValues[paramName] ?? paramConfig.default"
                  @change="updateParam(paramName, $event.target.checked)"
                  class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                >
                <span class="ml-2 text-sm text-gray-700">
                  {{ (currentValues[paramName] ?? paramConfig.default) ? '启用' : '禁用' }}
                </span>
              </label>
            </div>
            
            <div v-if="!isValidValue(paramName, currentValues[paramName])" class="mt-1 text-xs text-red-600">
              值超出允许范围
            </div>
          </div>
          
          <div class="flex items-center justify-between text-xs text-gray-500">
            <span>默认值: {{ paramConfig.default }}</span>
            <span v-if="paramConfig.min !== undefined && paramConfig.max !== undefined">
              范围: {{ paramConfig.min }} - {{ paramConfig.max }}
            </span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 重置按钮 -->
    <div v-if="Object.keys(hyperparams).length > 0" class="mt-6 pt-4 border-t">
      <button 
        @click="resetToDefaults"
        class="w-full px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
      >
        重置为默认值
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'

const props = defineProps({
  hyperparams: {
    type: Object,
    required: true
  },
  modelValue: {
    type: Object,
    default: () => ({})
  },
  algorithmId: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue'])

const currentValues = ref({})
const showAdvanced = ref(false)
const showPresets = ref(false)

// 初始化当前值
const initializeValues = () => {
  const values = {}
  for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
    // 优先使用传入的值，如果不存在则使用默认值
    if (paramName in props.modelValue && props.modelValue[paramName] !== undefined && props.modelValue[paramName] !== null) {
      values[paramName] = props.modelValue[paramName]
    } else {
      values[paramName] = paramConfig.default
    }
  }
  currentValues.value = values
}

// 更新参数值
const updateParam = (paramName, value) => {
  currentValues.value[paramName] = value
  emit('update:modelValue', { ...currentValues.value })
}

// 重置为默认值
const resetToDefaults = () => {
  const values = {}
  for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
    values[paramName] = paramConfig.default
  }
  currentValues.value = values
  emit('update:modelValue', values)
}

// 切换高级参数显示
const toggleAdvanced = () => {
  showAdvanced.value = !showAdvanced.value
}

// 切换预设显示
const togglePresets = () => {
  showPresets.value = !showPresets.value
}

// 获取基础参数
const getBasicParams = () => {
  const basicParams = {}
  for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
    if (!paramConfig.advanced) {
      basicParams[paramName] = paramConfig
    }
  }
  return basicParams
}

// 获取高级参数
const getAdvancedParams = () => {
  const advancedParams = {}
  for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
    if (paramConfig.advanced) {
      advancedParams[paramName] = paramConfig
    }
  }
  return advancedParams
}

// 检查是否有基础参数
const hasBasicParams = computed(() => {
  return Object.keys(getBasicParams()).length > 0
})

// 检查是否有高级参数
const hasAdvancedParams = computed(() => {
  return Object.keys(getAdvancedParams()).length > 0
})

// 验证参数值
const isValidValue = (paramName, value) => {
  const paramConfig = props.hyperparams[paramName]
  if (!paramConfig || value === undefined || value === null) return true
  
  if (paramConfig.min !== undefined && value < paramConfig.min) return false
  if (paramConfig.max !== undefined && value > paramConfig.max) return false
  
  return true
}

// 获取参数描述
const getParamDescription = (paramName) => {
  const descriptions = {
    'max_iter': '最大训练迭代次数',
    'C': '正则化强度，值越大正则化越弱',
    'kernel': '核函数类型',
    'n_neighbors': '用于分类的邻居数量',
    'max_depth': '决策树的最大深度',
    'min_samples_split': '分割内部节点所需的最小样本数',
    'n_estimators': '森林中树的数量',
    'learning_rate': '学习率，控制每次更新的步长',
    'n_clusters': '要形成的聚类数量',
    'eps': '两个样本之间的最大距离',
    'min_samples': '形成核心点所需的邻域样本数',
    'discount_factor': '未来奖励的折扣因子',
    'epsilon': '探索率，随机选择动作的概率'
  }
  return descriptions[paramName]
}

// 获取选择框选项（兼容数组和对象数组）
const getSelectOptions = (options) => {
  if (!options || !Array.isArray(options)) return []
  return options
}

// 获取选项的值（兼容字符串和对象）
const getOptionValue = (option) => {
  if (typeof option === 'string') return option
  if (typeof option === 'object' && option !== null) return option.value
  return String(option)
}

// 获取选项的标签（兼容字符串和对象）
const getOptionLabel = (option) => {
  if (typeof option === 'string') {
    return formatOptionName(option)
  }
  if (typeof option === 'object' && option !== null && option.label) {
    return option.label
  }
  return String(option)
}

// 格式化选项名称
const formatOptionName = (option) => {
  const optionNames = {
    'rbf': '径向基函数',
    'linear': '线性核',
    'poly': '多项式核',
    'sigmoid': 'Sigmoid核',
    'auto': '自动',
    'sqrt': '平方根',
    'log2': '对数',
    'uniform': '均匀分布',
    'distance': '距离加权'
  }
  return optionNames[option] || option
}

// 获取预设配置
const getPresets = () => {
  const algorithmId = props.algorithmId || 'default'
  
  console.log('[getPresets] 算法ID:', algorithmId)
  console.log('[getPresets] 当前超参数配置:', props.hyperparams)
  
  const presets = {
    'logistic_regression': [
      { name: '快速', values: { epochs: 100, learning_rate: 0.01 } },
      { name: '精确', values: { epochs: 1000, learning_rate: 0.001 } },
      { name: '平衡', values: { epochs: 500, learning_rate: 0.01 } }
    ],
    'svm': [
      { name: '快速', values: { epochs: 100, C: 1.0, kernel: 'linear' } },
      { name: '精确', values: { epochs: 1000, C: 10.0, kernel: 'rbf' } },
      { name: '平衡', values: { epochs: 500, C: 1.0, kernel: 'rbf' } }
    ],
    'knn': [
      { name: '快速', values: { epochs: 100, n_neighbors: 3 } },
      { name: '精确', values: { epochs: 1000, n_neighbors: 10 } },
      { name: '平衡', values: { epochs: 500, n_neighbors: 5 } }
    ],
    'decision_tree': [
      { name: '快速', values: { epochs: 100, max_depth: 5, min_samples_split: 10 } },
      { name: '精确', values: { epochs: 1000, max_depth: 20, min_samples_split: 2 } },
      { name: '平衡', values: { epochs: 500, max_depth: 10, min_samples_split: 5 } }
    ],
    'random_forest': [
      { name: '快速', values: { epochs: 100, n_estimators: 10, max_depth: 5 } },
      { name: '精确', values: { epochs: 1000, n_estimators: 100, max_depth: 10 } },
      { name: '平衡', values: { epochs: 500, n_estimators: 50, max_depth: 8 } }
    ],
    'gradient_boosting': [
      { name: '快速', values: { epochs: 100, n_estimators: 50, learning_rate: 0.1 } },
      { name: '精确', values: { epochs: 1000, n_estimators: 200, learning_rate: 0.05 } },
      { name: '平衡', values: { epochs: 500, n_estimators: 100, learning_rate: 0.1 } }
    ],
    'linear_regression': [
      { name: '快速', values: { epochs: 100, learning_rate: 0.01, fit_intercept: true } },
      { name: '精确', values: { epochs: 1000, learning_rate: 0.001, fit_intercept: true } },
      { name: '平衡', values: { epochs: 500, learning_rate: 0.01, fit_intercept: true } }
    ],
    'kmeans': [
      { name: '快速', values: { epochs: 100, n_clusters: 3, max_iter: 100 } },
      { name: '精确', values: { epochs: 1000, n_clusters: 5, max_iter: 300 } },
      { name: '平衡', values: { epochs: 500, n_clusters: 4, max_iter: 200 } }
    ],
    'pca': [
      { name: '快速', values: { n_components: 2 } },
      { name: '精确', values: { n_components: 5 } },
      { name: '平衡', values: { n_components: 3 } }
    ],
    'q_learning': [
      { name: '快速', values: { learning_rate: 0.1, discount_factor: 0.9, epsilon: 0.2 } },
      { name: '精确', values: { learning_rate: 0.05, discount_factor: 0.95, epsilon: 0.1 } },
      { name: '平衡', values: { learning_rate: 0.1, discount_factor: 0.9, epsilon: 0.1 } }
    ],
    'dqn': [
      { name: '快速', values: { learning_rate: 0.001, discount_factor: 0.95, epsilon: 0.2 } },
      { name: '精确', values: { learning_rate: 0.0005, discount_factor: 0.99, epsilon: 0.05 } },
      { name: '平衡', values: { learning_rate: 0.001, discount_factor: 0.95, epsilon: 0.1 } }
    ],
    'default': [
      { name: '重置为默认', values: {} }
    ]
  }
  
  const presetList = presets[algorithmId] || presets['default']
  console.log('[getPresets] 返回预设列表:', presetList)
  return presetList
}

// 应用预设
const applyPreset = (preset) => {
  console.log('[applyPreset] 应用预设:', preset)
  console.log('[applyPreset] 当前值:', currentValues.value)
  console.log('[applyPreset] 预设值:', preset.values)
  console.log('[applyPreset] 超参数配置:', props.hyperparams)
  
  // 如果预设值为空（重置为默认），则使用所有参数的默认值
  if (Object.keys(preset.values).length === 0) {
    const defaultValues = {}
    for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
      defaultValues[paramName] = paramConfig.default
    }
    // 使用 Object.assign 确保响应式更新
    Object.assign(currentValues.value, defaultValues)
    emit('update:modelValue', { ...currentValues.value })
    console.log('[applyPreset] 重置为默认值:', defaultValues)
  } else {
    // 应用预设值，但保留未在预设中的参数的当前值或默认值
    // 首先初始化所有参数为当前值或默认值
    for (const [paramName, paramConfig] of Object.entries(props.hyperparams)) {
      // 如果当前值不存在，使用默认值
      if (!(paramName in currentValues.value)) {
        currentValues.value[paramName] = paramConfig.default
      }
    }
    
    // 然后应用预设值（覆盖）
    for (const [paramName, paramValue] of Object.entries(preset.values)) {
      // 验证参数是否存在
      if (paramName in props.hyperparams) {
        currentValues.value[paramName] = paramValue
        console.log(`[applyPreset] 设置参数 ${paramName} = ${paramValue}`)
      } else {
        console.warn(`[applyPreset] 参数 ${paramName} 不在配置中，跳过`)
      }
    }
    
    // 触发更新
    emit('update:modelValue', { ...currentValues.value })
    console.log('[applyPreset] 应用后的值:', currentValues.value)
  }
  
  // 关闭预设面板
  showPresets.value = false
}

// 格式化参数名
const formatParamName = (paramName) => {
  const nameMap = {
    'max_iter': '最大迭代次数',
    'C': '正则化参数',
    'kernel': '核函数',
    'n_neighbors': '邻居数量',
    'max_depth': '最大深度',
    'min_samples_split': '最小分割样本数',
    'n_estimators': '估计器数量',
    'learning_rate': '学习率',
    'n_clusters': '聚类数量',
    'eps': '邻域半径',
    'min_samples': '最小样本数',
    'discount_factor': '折扣因子',
    'epsilon': '探索率'
  }
  return nameMap[paramName] || paramName
}

// 监听超参数变化
watch(() => props.hyperparams, initializeValues, { immediate: true })
watch(() => props.modelValue, initializeValues, { immediate: true })
</script>

<style scoped>
.hyperparam-editor {
  @apply bg-white rounded-lg shadow p-6;
}
</style>