<template>
  <div class="bg-white rounded-lg shadow p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">模型训练</h2>
    
    <div class="space-y-4">
      <!-- 实时调参模式 -->
      <div class="flex items-center">
        <input 
          type="checkbox" 
          id="realtime"
          :checked="realTimeMode"
          @change="$emit('toggle-realtime')"
          class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
        >
        <label for="realtime" class="ml-2 block text-sm text-gray-700">
          实时调参模式 (自动训练)
        </label>
      </div>

      <!-- 训练按钮 -->
      <button 
        @click="$emit('start-training')"
        :disabled="disabled || isTraining"
        class="w-full flex items-center justify-center px-4 py-3 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        <svg v-if="isTraining" class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <svg v-else class="-ml-1 mr-3 h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1m4 0h1m-6 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        {{ isTraining ? '训练中...' : '开始训练' }}
      </button>

      <!-- 训练状态显示 -->
      <div v-if="training" class="space-y-3">
        <!-- 进度条 -->
        <div v-if="training.status === 'training'">
          <div class="flex justify-between text-sm text-gray-600 mb-1">
            <span>训练进度</span>
            <span>{{ Math.round(training.progress * 100) }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-2">
            <div 
              class="bg-blue-600 h-2 rounded-full transition-all duration-300"
              :style="{ width: `${training.progress * 100}%` }"
            ></div>
          </div>
        </div>

        <!-- 状态信息 -->
        <div class="bg-gray-50 rounded-md p-3">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-medium text-gray-900">训练状态</span>
            <span 
              class="px-2 py-1 text-xs font-medium rounded-full"
              :class="getStatusClass(training.status)"
            >
              {{ getStatusText(training.status) }}
            </span>
          </div>
          
          <p class="text-sm text-gray-600">{{ training.message }}</p>
          
          <!-- 训练日志 -->
          <div v-if="training.logs && training.logs.length > 0" class="mt-3">
            <h4 class="text-sm font-medium text-gray-900 mb-2">训练日志</h4>
            <div class="bg-white rounded border p-2 max-h-32 overflow-y-auto">
              <div 
                v-for="(log, index) in training.logs.slice(-5)" 
                :key="index"
                class="text-xs text-gray-600 mb-1"
              >
                <span class="text-gray-400">[{{ formatTime(log.timestamp) }}]</span> {{ log.message }}
              </div>
            </div>
          </div>
        </div>

        <!-- 性能指标预览 -->
        <div v-if="training.metrics" class="bg-white rounded-md p-3 border">
          <h4 class="text-sm font-medium text-gray-900 mb-2">性能预览</h4>
          <div class="grid grid-cols-2 gap-2 text-xs">
            <div 
              v-for="(value, key) in training.metrics" 
              :key="key"
              class="flex justify-between"
            >
              <span class="text-gray-600">{{ formatMetricName(key) }}:</span>
              <span class="font-medium">{{ formatMetric(value) }}</span>
            </div>
          </div>
        </div>

        <!-- 实时调参状态 -->
        <div v-if="realTimeMode && training.status === 'training'" class="bg-blue-50 rounded-md p-3">
          <div class="flex items-center">
            <svg class="h-4 w-4 text-blue-600 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span class="text-sm text-blue-800">实时调参模式：参数变化将自动触发重新训练</span>
          </div>
        </div>
      </div>

      <!-- 训练完成后的操作 -->
      <div v-if="training && training.status === 'completed'" class="space-y-2">
        <button 
          @click="downloadResults"
          class="w-full px-4 py-2 text-sm bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors"
        >
          下载训练结果
        </button>
        <button 
          @click="exportModel"
          class="w-full px-4 py-2 text-sm bg-purple-600 text-white rounded-md hover:bg-purple-700 transition-colors"
        >
          导出模型
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

// Props
const props = defineProps({
  disabled: {
    type: Boolean,
    default: false
  },
  training: {
    type: Object,
    default: null
  },
  realTimeMode: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['start-training', 'toggle-realtime'])

// 计算属性
const isTraining = computed(() => {
  return props.training && props.training.status === 'training'
})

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

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  return new Date(timestamp).toLocaleTimeString()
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

const downloadResults = () => {
  // 实现下载训练结果的逻辑
  console.log('下载训练结果')
}

const exportModel = () => {
  // 实现导出模型的逻辑
  console.log('导出模型')
}
</script>