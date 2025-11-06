<template>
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
          @click="$emit('dataset-selected', id)"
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
        <!-- 文件上传区域 -->
        <div 
          class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 transition-colors cursor-pointer"
          @click="triggerFileInput"
          @dragover.prevent
          @drop.prevent="handleFileDrop"
        >
          <input 
            ref="fileInput"
            type="file" 
            accept=".csv"
            class="hidden"
            @change="handleFileSelect"
          >
          <div class="text-gray-600">
            <svg class="mx-auto h-12 w-12 text-gray-400" stroke="currentColor" fill="none" viewBox="0 0 48 48">
              <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            <p class="mt-2">点击或拖拽CSV文件到这里</p>
            <p class="text-sm text-gray-500">支持.csv格式</p>
          </div>
        </div>

        <!-- 上传进度 -->
        <div v-if="uploading" class="text-sm text-blue-600">
          <div class="flex items-center">
            <svg class="animate-spin -ml-1 mr-3 h-4 w-4 text-blue-600" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            正在上传...
          </div>
        </div>
      </div>
    </div>

    <!-- 数据集预览 -->
    <div v-if="currentDataset" class="border-t pt-6 mt-6">
      <!-- 调试信息 -->
      <div class="text-xs text-gray-400 mb-2" v-if="true">
        调试: datasetId={{ currentDataset?.id }}, 
        数据行数={{ datasetTableData?.length || 0 }}, 
        加载中={{ loadingTableData }},
        previewRows长度={{ previewRows.length }}
      </div>
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-medium text-gray-700">数据预览</h3>
        <div class="flex items-center space-x-2">
          <button
            @click="showDataTable = true; showVisualization = false"
            :class="[
              'px-3 py-1 text-xs rounded-md transition-colors',
              showDataTable ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            ]"
          >
            数据表格
          </button>
          <button
            @click="showDataTable = false; showVisualization = true"
            :class="[
              'px-3 py-1 text-xs rounded-md transition-colors',
              showVisualization ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            ]"
          >
            数据可视化
          </button>
        </div>
      </div>

      <!-- 数据表格 -->
      <div v-if="showDataTable" class="overflow-x-auto overflow-y-auto max-h-48 border border-gray-200 rounded-md">
        <!-- 加载状态 -->
        <div v-if="loadingTableData" class="flex items-center justify-center h-48">
          <div class="text-center">
            <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto mb-2"></div>
            <p class="text-xs text-gray-600">正在加载数据...</p>
          </div>
        </div>
        <!-- 数据表格 - 检查数据是否存在 -->
        <div v-else-if="previewRows && previewRows.length > 0">
          <table class="min-w-full text-xs">
            <thead class="bg-gray-50 sticky top-0 z-10">
              <tr>
                <th 
                  v-for="(column, index) in previewColumns" 
                  :key="index"
                  class="px-2 py-1 text-left font-medium text-gray-500 whitespace-nowrap"
                >
                  {{ column }}
                </th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-200 bg-white">
              <tr v-for="(row, index) in previewRows" :key="index">
                <td 
                  v-for="(value, colIndex) in previewColumns" 
                  :key="colIndex"
                  class="px-2 py-1 text-gray-900 whitespace-nowrap"
                >
                  {{ formatCellValue(row[value]) }}
                </td>
              </tr>
            </tbody>
          </table>
          <p class="text-xs text-gray-500 mt-2 px-2">
            显示前50行数据
          </p>
        </div>
        <!-- 无数据状态 -->
        <div v-else class="flex items-center justify-center h-48 text-gray-500">
          <p class="text-xs">暂无数据</p>
        </div>
      </div>

      <!-- 数据可视化 -->
      <div v-if="showVisualization" class="space-y-4">
        <!-- 可视化类型切换 -->
        <div class="flex items-center space-x-4">
          <div class="flex items-center space-x-2">
            <label class="text-sm font-medium text-gray-700">分析类型:</label>
            <select 
              v-model="visualizationType" 
              @change="loadVisualizationData"
              class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="univariate">单变量分析</option>
              <option value="multivariate">多变量分析</option>
            </select>
          </div>
        </div>

        <!-- 可视化内容 -->
        <div class="bg-white border rounded-lg p-4 min-h-96">
          <!-- 加载状态 -->
          <div v-if="loadingVisualization" class="flex items-center justify-center h-96">
            <div class="text-center">
              <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
              <p class="text-gray-600">正在生成可视化数据...</p>
            </div>
          </div>

          <!-- 单变量分析 -->
          <div v-else-if="visualizationType === 'univariate' && univariateData">
            <UnivariateChart :data="univariateData" />
          </div>

          <!-- 多变量分析 -->
          <div v-else-if="visualizationType === 'multivariate' && multivariateData">
            <MultivariateChart :data="multivariateData" />
          </div>

          <!-- 无数据状态 -->
          <div v-else class="flex items-center justify-center h-96 text-gray-500">
            <div class="text-center">
              <div class="text-4xl mb-2">📊</div>
              <p>请选择分析类型</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import UnivariateChart from './charts/UnivariateChart.vue'
import MultivariateChart from './charts/MultivariateChart.vue'

// Props
const props = defineProps({
  datasets: {
    type: Object,
    required: true
  },
  currentDataset: {
    type: Object,
    default: null
  }
})

// Emits
const emit = defineEmits(['dataset-selected', 'dataset-uploaded'])

// 响应式数据
const fileInput = ref(null)
const uploading = ref(false)
const showDataTable = ref(true)
const showVisualization = ref(false)
const visualizationType = ref('univariate')
const loadingVisualization = ref(false)
const univariateData = ref(null)
const multivariateData = ref(null)
const datasetTableData = ref([]) // 存储加载的实际数据集数据
const loadingTableData = ref(false) // 数据加载状态

// 计算属性
const previewColumns = computed(() => {
  // 优先从实际加载的数据中获取列名
  if (datasetTableData.value && datasetTableData.value.length > 0) {
    return Object.keys(datasetTableData.value[0] || {})
  }
  
  // 如果没有数据，从currentDataset的preview中获取列名
  if (props.currentDataset && props.currentDataset.preview && props.currentDataset.preview.length > 0) {
    return Object.keys(props.currentDataset.preview[0] || {})
  }
  
  return []
})

const previewRows = computed(() => {
  // 优先使用实际从API加载的数据
  if (datasetTableData.value && Array.isArray(datasetTableData.value) && datasetTableData.value.length > 0) {
    return datasetTableData.value
  }
  
  // 如果没有加载数据，使用currentDataset的preview作为fallback
  if (props.currentDataset && props.currentDataset.preview && Array.isArray(props.currentDataset.preview)) {
    return props.currentDataset.preview.slice(0, 50)
  }
  
  return []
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

const formatCellValue = (value) => {
  if (value === null || value === undefined) return '-'
  if (typeof value === 'string' && value.length > 20) {
    return value.substring(0, 20) + '...'
  }
  return value
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    uploadFile(file)
  }
}

const handleFileDrop = (event) => {
  const files = event.dataTransfer.files
  if (files.length > 0) {
    uploadFile(files[0])
  }
}

const uploadFile = async (file) => {
  if (!file.name.endsWith('.csv')) {
    alert('请选择CSV文件')
    return
  }
  
  uploading.value = true
  try {
    // 后端接口调用：POST /datasets/upload
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await fetch('/api/datasets/upload', {
      method: 'POST',
      body: formData
    })
    
    if (!response.ok) {
      throw new Error(`上传失败: ${response.statusText}`)
    }
    
    const result = await response.json()
    emit('dataset-uploaded', file)
    
  } catch (error) {
    console.error('上传失败:', error)
    alert('上传数据集失败: ' + error.message)
  } finally {
    uploading.value = false
  }
}

// 加载可视化数据
const loadVisualizationData = async () => {
  if (!props.currentDataset) return
  
  loadingVisualization.value = true
  
  try {
    const response = await fetch(`/api/datasets/${props.currentDataset.id}/visualization?viz_type=${visualizationType.value}`)
    if (response.ok) {
      const result = await response.json()
      
      if (visualizationType.value === 'univariate') {
        univariateData.value = result.data
      } else if (visualizationType.value === 'multivariate') {
        multivariateData.value = result.data
      }
    } else {
      console.error('加载可视化数据失败:', response.statusText)
    }
  } catch (error) {
    console.error('加载可视化数据出错:', error)
  } finally {
    loadingVisualization.value = false
  }
}

// 加载数据集表格数据（前50行）- 只从API获取实际数据
const loadDatasetTableData = async (datasetId) => {
  if (!datasetId) {
    console.warn('[数据预览] datasetId为空，无法加载数据')
    datasetTableData.value = []
    return
  }
  
  console.log(`[数据预览] 开始加载数据集: ${datasetId}`)
  loadingTableData.value = true
  datasetTableData.value = [] // 清空旧数据
  
  try {
    const url = `/api/datasets/${datasetId}/preview?rows=50`
    console.log(`[数据预览] 请求URL: ${url}`)
    const response = await fetch(url)
    
    console.log(`[数据预览] 响应状态: ${response.status}`)
    
    if (!response.ok) {
      const errorText = await response.text()
      console.error(`[数据预览] 加载失败 (${response.status}):`, errorText)
      // 如果404，说明后端没有这个数据集，使用fallback
      if (response.status === 404) {
        console.warn('[数据预览] 后端数据集不存在，尝试使用本地preview数据')
        // 尝试使用currentDataset的preview数据作为fallback
        if (props.currentDataset && props.currentDataset.preview) {
          datasetTableData.value = props.currentDataset.preview.slice(0, 50)
          console.log(`[数据预览] 使用本地preview数据，${datasetTableData.value.length}行`)
          return
        }
      }
      throw new Error(`HTTP ${response.status}: ${errorText}`)
    }
    
    const result = await response.json()
    console.log(`[数据预览] API返回:`, {
      hasPreview: !!result.preview,
      previewLength: result.preview?.length || 0,
      columns: result.columns?.length || 0
    })
    
    // 确保使用API返回的实际数据
    if (result && result.preview && Array.isArray(result.preview) && result.preview.length > 0) {
      datasetTableData.value = result.preview
      console.log(`[数据预览] ✅ 成功加载 ${result.preview.length} 行数据`)
    } else {
      console.warn('[数据预览] API返回数据为空或格式不正确，尝试使用本地preview')
      // 如果API返回空，尝试使用preview作为fallback
      if (props.currentDataset && props.currentDataset.preview) {
        datasetTableData.value = props.currentDataset.preview.slice(0, 50)
        console.log(`[数据预览] 使用本地preview数据，${datasetTableData.value.length}行`)
      } else {
        datasetTableData.value = []
      }
    }
  } catch (error) {
    console.error('[数据预览] 加载异常:', error)
    // 错误时尝试使用preview作为fallback
    if (props.currentDataset && props.currentDataset.preview) {
      datasetTableData.value = props.currentDataset.preview.slice(0, 50)
      console.log(`[数据预览] 异常时使用本地preview数据，${datasetTableData.value.length}行`)
    } else {
      datasetTableData.value = []
    }
  } finally {
    loadingTableData.value = false
    console.log(`[数据预览] 加载完成，最终数据行数: ${datasetTableData.value?.length || 0}`)
  }
}

// 监听数据集变化，加载数据
watch(() => props.currentDataset?.id, (datasetId, oldId) => {
  console.log(`[Watch] 数据集ID变化: ${oldId} -> ${datasetId}`)
  
  if (datasetId) {
    showDataTable.value = true
    showVisualization.value = false
    univariateData.value = null
    multivariateData.value = null
    loadDatasetTableData(datasetId)
  } else {
    console.log('[Watch] datasetId为空，清空数据')
    datasetTableData.value = []
  }
}, { immediate: true })

// 同时监听整个currentDataset对象，确保能响应
watch(() => props.currentDataset, (newDataset, oldDataset) => {
  console.log('[Watch currentDataset] 对象变化:', {
    oldId: oldDataset?.id,
    newId: newDataset?.id,
    newName: newDataset?.name,
    hasPreview: !!(newDataset?.preview)
  })
  
  if (newDataset?.id) {
    // 如果ID变化了，重新加载数据
    if (!oldDataset || oldDataset.id !== newDataset.id) {
      loadDatasetTableData(newDataset.id)
    }
  }
}, { deep: true, immediate: true })
</script>