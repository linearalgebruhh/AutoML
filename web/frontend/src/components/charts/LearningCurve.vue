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
      text: '学习曲线',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['训练集', '验证集'],
      top: 30
    },
    xAxis: {
      type: 'category',
      name: '训练样本数'
    },
    yAxis: {
      type: 'value',
      name: '准确率'
    },
    series: [
      {
        name: '训练集',
        type: 'line',
        data: props.data.train_scores || []
      },
      {
        name: '验证集',
        type: 'line',
        data: props.data.val_scores || []
      }
    ]
  }
  
  chartInstance.setOption(option)
}
</script>