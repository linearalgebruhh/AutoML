<template>
  <div class="h-full">
    <!-- 单变量分析控制 -->
    <div class="mb-4 flex items-center justify-between">
      <h3 class="text-lg font-semibold text-gray-900">单变量分析</h3>
      <div class="flex items-center space-x-4">
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">图表类型:</label>
          <select 
            v-model="selectedChartType" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="bar">条形图 (分类变量)</option>
            <option value="box">箱线图 (连续变量)</option>
          </select>
        </div>
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">变量:</label>
          <select 
            v-model="selectedVariable" 
            class="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option v-for="option in variableOptions" :key="option.value" :value="option.value">
              {{ option.label }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <!-- 图表容器 -->
    <div class="h-96 bg-white border rounded-lg p-4">
      <!-- 条形图 -->
      <div v-if="selectedChartType === 'bar' && barChartData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">{{ barChartData.column }}</h4>
          <div class="text-sm text-gray-600">
            总类别: {{ barChartData.total_categories }} | 
            缺失值: {{ barChartData.missing_values }}
          </div>
        </div>
        <div class="h-80">
          <BarChart :data="barChartData" />
        </div>
      </div>

      <!-- 箱线图 -->
      <div v-else-if="selectedChartType === 'box' && boxPlotData" class="h-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-md font-medium text-gray-800">{{ boxPlotData.column }}</h4>
          <div class="text-sm text-gray-600">
            均值: {{ boxPlotData.mean.toFixed(2) }} | 
            标准差: {{ boxPlotData.std.toFixed(2) }} | 
            异常值: {{ boxPlotData.outlier_count }}
          </div>
        </div>
        <div class="h-80">
          <BoxPlot :data="boxPlotData" />
        </div>
      </div>

      <!-- 无数据状态 -->
      <div v-else class="flex items-center justify-center h-full text-gray-500">
        <div class="text-center">
          <div class="text-4xl mb-2">📊</div>
          <p>请选择变量和图表类型</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import BarChart from './BarChart.vue'
import BoxPlot from './BoxPlot.vue'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const selectedChartType = ref('bar')
const selectedVariable = ref('')

// 计算属性
const variableOptions = computed(() => {
  const options = []
  
  if (props.data.bar_charts && props.data.bar_charts.length > 0) {
    props.data.bar_charts.forEach(chart => {
      options.push({
        value: `bar_${chart.column}`,
        label: `${chart.column} (分类)`,
        type: 'bar',
        data: chart
      })
    })
  }
  
  if (props.data.box_plots && props.data.box_plots.length > 0) {
    props.data.box_plots.forEach(plot => {
      options.push({
        value: `box_${plot.column}`,
        label: `${plot.column} (连续)`,
        type: 'box',
        data: plot
      })
    })
  }
  
  return options
})

const barChartData = computed(() => {
  if (selectedVariable.value.startsWith('bar_')) {
    const column = selectedVariable.value.replace('bar_', '')
    return props.data.bar_charts?.find(chart => chart.column === column)
  }
  return null
})

const boxPlotData = computed(() => {
  if (selectedVariable.value.startsWith('box_')) {
    const column = selectedVariable.value.replace('box_', '')
    return props.data.box_plots?.find(plot => plot.column === column)
  }
  return null
})

// 监听变量选择变化，自动调整图表类型
watch(selectedVariable, (newValue) => {
  if (newValue.startsWith('bar_')) {
    selectedChartType.value = 'bar'
  } else if (newValue.startsWith('box_')) {
    selectedChartType.value = 'box'
  }
})

// 初始化选择第一个变量
watch(() => props.data, (newData) => {
  if (newData) {
    console.log('[UnivariateChart] 数据更新:', {
      hasBarCharts: !!(newData.bar_charts && newData.bar_charts.length > 0),
      barChartsCount: newData.bar_charts?.length || 0,
      hasBoxPlots: !!(newData.box_plots && newData.box_plots.length > 0),
      boxPlotsCount: newData.box_plots?.length || 0,
      totalOptions: variableOptions.value.length
    })
    
    if (variableOptions.value.length > 0) {
      selectedVariable.value = variableOptions.value[0].value
    } else {
      // 如果没有可用选项，清空选择
      selectedVariable.value = ''
    }
  }
}, { immediate: true })
</script>
