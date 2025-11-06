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
  
  const { xs, ys, preds } = props.data
  
  // 创建网格数据
  const gridData = []
  for (let i = 0; i < xs.length; i++) {
    for (let j = 0; j < ys.length; j++) {
      gridData.push([xs[i], ys[j], preds[i * ys.length + j]])
    }
  }
  
  const option = {
    title: {
      text: '决策边界可视化',
      left: 'center'
    },
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return `X: ${params.data[0].toFixed(3)}<br/>Y: ${params.data[1].toFixed(3)}<br/>预测: ${params.data[2]}`
      }
    },
    xAxis: {
      type: 'value',
      name: '特征 1'
    },
    yAxis: {
      type: 'value',
      name: '特征 2'
    },
    series: [{
      name: '决策边界',
      type: 'heatmap',
      data: gridData,
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  }
  
  chartInstance.setOption(option)
}
</script>
