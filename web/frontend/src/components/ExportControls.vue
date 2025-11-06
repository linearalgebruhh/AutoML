<template>
  <div class="bg-white rounded-lg shadow p-6">
    <h2 class="text-lg font-semibold text-gray-900 mb-4">导出结果</h2>
    
    <div class="space-y-4">
      <!-- 导出选项 -->
      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">选择导出内容</h3>
        <div class="space-y-2">
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="exportOptions.charts"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">可视化图表</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="exportOptions.metrics"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">性能指标</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="exportOptions.model"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">训练模型</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="checkbox" 
              v-model="exportOptions.data"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            >
            <span class="ml-2 text-sm text-gray-700">训练数据</span>
          </label>
        </div>
      </div>

      <!-- 导出格式 -->
      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">导出格式</h3>
        <div class="grid grid-cols-2 gap-2">
          <label class="flex items-center">
            <input 
              type="radio" 
              v-model="exportFormat"
              value="png"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300"
            >
            <span class="ml-2 text-sm text-gray-700">PNG图片</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="radio" 
              v-model="exportFormat"
              value="pdf"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300"
            >
            <span class="ml-2 text-sm text-gray-700">PDF文档</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="radio" 
              v-model="exportFormat"
              value="json"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300"
            >
            <span class="ml-2 text-sm text-gray-700">JSON数据</span>
          </label>
          
          <label class="flex items-center">
            <input 
              type="radio" 
              v-model="exportFormat"
              value="csv"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300"
            >
            <span class="ml-2 text-sm text-gray-700">CSV表格</span>
          </label>
        </div>
      </div>

      <!-- 导出按钮 -->
      <div class="space-y-2">
        <button 
          @click="exportAll"
          :disabled="!hasSelectedOptions"
          class="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          导出全部
        </button>
        
        <div class="grid grid-cols-2 gap-2">
          <button 
            @click="exportCharts"
            :disabled="!exportOptions.charts"
            class="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            导出图表
          </button>
          
          <button 
            @click="exportReport"
            :disabled="!exportOptions.metrics"
            class="px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            导出报告
          </button>
        </div>
      </div>

      <!-- 导出历史 -->
      <div v-if="exportHistory.length > 0" class="border-t pt-4">
        <h3 class="text-sm font-medium text-gray-700 mb-3">导出历史</h3>
        <div class="space-y-2 max-h-32 overflow-y-auto">
          <div 
            v-for="(item, index) in exportHistory" 
            :key="index"
            class="flex items-center justify-between p-2 bg-gray-50 rounded text-sm"
          >
            <div>
              <span class="font-medium">{{ item.name }}</span>
              <span class="text-gray-500 ml-2">{{ item.format }}</span>
            </div>
            <div class="flex items-center space-x-2">
              <span class="text-gray-500">{{ formatTime(item.timestamp) }}</span>
              <button 
                @click="downloadFile(item)"
                class="text-blue-600 hover:text-blue-800"
              >
                下载
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 导出状态 -->
      <div v-if="isExporting" class="bg-blue-50 rounded-md p-3">
        <div class="flex items-center">
          <svg class="animate-spin h-4 w-4 text-blue-600 mr-2" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <span class="text-sm text-blue-800">正在导出...</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

// Props
const props = defineProps({
  visualizationData: {
    type: Object,
    default: () => ({})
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
  }
})

// 响应式数据
const exportOptions = ref({
  charts: true,
  metrics: true,
  model: false,
  data: false
})
const exportFormat = ref('png')
const exportHistory = ref([])
const isExporting = ref(false)

// 计算属性
const hasSelectedOptions = computed(() => {
  return Object.values(exportOptions.value).some(option => option)
})

// 方法
const exportAll = async () => {
  isExporting.value = true
  
  try {
    const timestamp = new Date().toISOString()
    const fileName = `automl_results_${timestamp}.${exportFormat.value}`
    
    // 模拟导出过程
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 添加到导出历史
    exportHistory.value.unshift({
      name: fileName,
      format: exportFormat.value,
      timestamp: timestamp,
      size: '2.5MB'
    })
    
    console.log('导出完成:', fileName)
  } catch (error) {
    console.error('导出失败:', error)
  } finally {
    isExporting.value = false
  }
}

const exportCharts = async () => {
  isExporting.value = true
  
  try {
    // 后端接口调用：导出图表
    const response = await fetch('/api/export/charts', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        format: exportFormat.value,
        visualization_data: props.visualizationData
      })
    })
    
    if (!response.ok) {
      throw new Error('导出图表失败')
    }
    
    const blob = await response.blob()
    downloadBlob(blob, `charts.${exportFormat.value}`)
    
  } catch (error) {
    console.error('导出图表失败:', error)
    // 模拟导出
    await new Promise(resolve => setTimeout(resolve, 1000))
    downloadBlob(new Blob(['模拟图表数据']), `charts.${exportFormat.value}`)
  } finally {
    isExporting.value = false
  }
}

const exportReport = async () => {
  isExporting.value = true
  
  try {
    // 后端接口调用：导出报告
    const response = await fetch('/api/export/report', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        format: exportFormat.value,
        metrics: props.metrics,
        dataset: props.dataset,
        algorithm: props.algorithm
      })
    })
    
    if (!response.ok) {
      throw new Error('导出报告失败')
    }
    
    const blob = await response.blob()
    downloadBlob(blob, `report.${exportFormat.value}`)
    
  } catch (error) {
    console.error('导出报告失败:', error)
    // 模拟导出
    await new Promise(resolve => setTimeout(resolve, 1000))
    downloadBlob(new Blob(['模拟报告数据']), `report.${exportFormat.value}`)
  } finally {
    isExporting.value = false
  }
}

const downloadBlob = (blob, filename) => {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const downloadFile = (item) => {
  // 模拟下载文件
  const blob = new Blob([`模拟文件内容: ${item.name}`])
  downloadBlob(blob, item.name)
}

const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleString()
}
</script>
