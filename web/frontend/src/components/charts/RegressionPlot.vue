<template>
  <div ref="chartRef" class="w-full h-full"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  }
})

const chartRef = ref(null)
let chartInstance = null

watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

onMounted(() => {
  initChart()
})

const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value)
    updateChart()
    
    window.addEventListener('resize', () => {
      chartInstance?.resize()
    })
  }
}

const updateChart = () => {
  if (!chartInstance || !props.data || props.data.length === 0) {
    console.warn('[RegressionPlot] 无数据或数据为空')
    return
  }
  
  console.log('[RegressionPlot] 数据:', props.data)
  
  // 提取数据
  const x = props.data.map(d => d.x ?? d.x_true ?? 0)
  const y_true = props.data.map(d => d.y_true ?? d.y ?? 0)
  const y_pred = props.data.map(d => d.y_pred ?? d.prediction ?? 0)
  
  // 计算完美预测线
  const minVal = Math.min(...y_true, ...y_pred)
  const maxVal = Math.max(...y_true, ...y_pred)
  
  const option = {
    title: {
      text: '真实值 vs 预测值',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      formatter: (params) => {
        const point = params[0]
        const idx = point.dataIndex
        return `样本 ${idx + 1}<br/>
                真实值: ${y_true[idx].toFixed(3)}<br/>
                预测值: ${y_pred[idx].toFixed(3)}<br/>
                误差: ${Math.abs(y_true[idx] - y_pred[idx]).toFixed(3)}`
      }
    },
    legend: {
      data: ['真实值', '预测值', '完美预测线'],
      top: 30
    },
    xAxis: {
      type: 'value',
      name: '样本索引',
      scale: true
    },
    yAxis: {
      type: 'value',
      name: '值',
      scale: true
    },
    series: [
      {
        name: '真实值',
        type: 'scatter',
        data: y_true.map((y, i) => [x[i], y]),
        symbolSize: 8,
        itemStyle: {
          color: '#3b82f6'
        }
      },
      {
        name: '预测值',
        type: 'scatter',
        data: y_pred.map((y, i) => [x[i], y]),
        symbolSize: 8,
        itemStyle: {
          color: '#ef4444'
        }
      },
      {
        name: '完美预测线',
        type: 'line',
        data: [[minVal, minVal], [maxVal, maxVal]],
        lineStyle: {
          type: 'dashed',
          color: '#10b981'
        },
        symbol: 'none'
      }
    ]
  }
  
  chartInstance.setOption(option)
}
</script>
