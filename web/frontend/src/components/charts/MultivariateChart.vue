<template>
  <div class="h-full">
    <!-- 多变量分析控制 -->
    <div class="mb-4 flex items-center justify-between">
      <h3 class="text-lg font-semibold text-gray-900">多变量分析</h3>
      <div class="flex items-center space-x-4">
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">图表类型:</label>
          <select 
            v-model="selectedChartType" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="heatmap">相关性热力图</option>
            <option value="scatter">散点图矩阵</option>
          </select>
        </div>
        <div v-if="selectedChartType === 'scatter'" class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">散点图:</label>
          <select 
            v-model="selectedScatterPlot" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option v-for="plot in scatterPlotOptions" :key="plot.value" :value="plot.value">
              {{ plot.label }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <!-- 图表容器 -->
    <div class="h-96 bg-white border rounded-lg p-4">
      <!-- 相关性热力图 -->
      <div v-if="selectedChartType === 'heatmap' && heatmapData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">变量相关性热力图</h4>
          <div class="text-sm text-gray-600">
            相关系数范围: {{ heatmapData.min_correlation.toFixed(3) }} ~ {{ heatmapData.max_correlation.toFixed(3) }}
          </div>
        </div>
        <div class="h-80">
          <CorrelationHeatmap :data="heatmapData" />
        </div>
      </div>

      <!-- 散点图 -->
      <div v-else-if="selectedChartType === 'scatter' && scatterData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">{{ scatterData.x_column }} vs {{ scatterData.y_column }}</h4>
          <div class="text-sm text-gray-600">
            相关系数: {{ scatterData.correlation.toFixed(3) }}
          </div>
        </div>
        <div class="h-80">
          <ScatterPlot :data="scatterData" />
        </div>
      </div>

      <!-- 无数据状态 -->
      <div v-else class="flex items-center justify-center h-full text-gray-500">
        <div class="text-center">
          <div class="text-4xl mb-2">📈</div>
          <p>请选择图表类型</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import CorrelationHeatmap from './CorrelationHeatmap.vue'
import ScatterPlot from './ScatterPlot.vue'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const selectedChartType = ref('heatmap')
const selectedScatterPlot = ref('')

// 计算属性
const heatmapData = computed(() => {
  return props.data.correlation_heatmap
})

const scatterPlotOptions = computed(() => {
  if (!props.data.scatter_plots) return []
  
  return props.data.scatter_plots.map((plot, index) => ({
    value: index,
    label: `${plot.x_column} vs ${plot.y_column} (r=${plot.correlation.toFixed(3)})`,
    data: plot
  }))
})

const scatterData = computed(() => {
  if (selectedScatterPlot.value !== '' && props.data.scatter_plots) {
    return props.data.scatter_plots[selectedScatterPlot.value]
  }
  return null
})

// 监听数据变化
watch(() => props.data, (newData) => {
  if (newData) {
    console.log('[MultivariateChart] 数据更新:', {
      hasHeatmap: !!newData.correlation_heatmap,
      hasScatterPlots: !!(newData.scatter_plots && newData.scatter_plots.length > 0),
      scatterPlotsCount: newData.scatter_plots?.length || 0
    })
    
    if (newData.scatter_plots && newData.scatter_plots.length > 0) {
      selectedScatterPlot.value = 0
    } else {
      selectedScatterPlot.value = ''
    }
  }
}, { immediate: true })
</script>
