<template>
  <div ref="chartRef" class="w-full h-full"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const chartRef = ref(null)
let chartInstance = null

// 监听数据变化
watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

// 生命周期
onMounted(() => {
  initChart()
})

// 方法
const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
    
    // 响应式处理
    window.addEventListener('resize', () => {
      chartInstance?.resize()
    })
  }
}

const updateChart = () => {
  if (!chartInstance || !props.data) return
  
  const option = {
    title: {
      text: '特征重要性',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: {
      type: 'value',
      name: '重要性分数'
    },
    yAxis: {
      type: 'category',
      data: props.data.features || [],
      name: '特征'
    },
    series: [{
      name: '重要性',
      type: 'bar',
      data: props.data.importance || []
    }]
  }
  
  chartInstance.setOption(option)
}
</script>
