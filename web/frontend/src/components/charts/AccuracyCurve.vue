<template>
  <div class="h-full w-full">
    <div ref="chartContainer" class="h-full w-full"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'

// Props
const props = defineProps({
  data: {
    type: Object,
    required: true
  }
})

// 响应式数据
const chartContainer = ref(null)
let chartInstance = null

// 生成图表配置
const getChartOption = () => {
  if (!props.data || !props.data.epochs) return {}
  
  const { epochs, train_accuracy, val_accuracy } = props.data
  
  return {
    title: {
      text: '训练/验证准确率曲线',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        let result = `Epoch ${params[0].dataIndex + 1}<br/>`
        params.forEach(param => {
          result += `${param.seriesName}: ${(param.data * 100).toFixed(2)}%<br/>`
        })
        return result
      }
    },
    legend: {
      data: ['训练准确率', '验证准确率'],
      top: '5%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: epochs,
      name: 'Epoch',
      axisLabel: {
        formatter: '{value}'
      }
    },
    yAxis: {
      type: 'value',
      name: 'Accuracy',
      min: 0,
      max: 1,
      axisLabel: {
        formatter: function(value) {
          return (value * 100).toFixed(0) + '%'
        }
      }
    },
    series: [
      {
        name: '训练准确率',
        type: 'line',
        data: train_accuracy,
        smooth: true,
        lineStyle: {
          width: 2
        },
        itemStyle: {
          color: '#10B981'
        },
        emphasis: {
          itemStyle: {
            color: '#059669'
          }
        }
      },
      {
        name: '验证准确率',
        type: 'line',
        data: val_accuracy,
        smooth: true,
        lineStyle: {
          width: 2
        },
        itemStyle: {
          color: '#F59E0B'
        },
        emphasis: {
          itemStyle: {
            color: '#D97706'
          }
        }
      }
    ]
  }
}

// 初始化图表
const initChart = async () => {
  if (!chartContainer.value) return
  
  await nextTick()
  
  if (chartInstance) {
    chartInstance.dispose()
  }
  
  chartInstance = echarts.init(chartContainer.value)
  chartInstance.setOption(getChartOption())
  
  // 监听窗口大小变化
  window.addEventListener('resize', () => {
    if (chartInstance) {
      chartInstance.resize()
    }
  })
}

// 更新图表
const updateChart = () => {
  if (chartInstance) {
    chartInstance.setOption(getChartOption(), true)
  }
}

// 监听数据变化
watch(() => props.data, () => {
  updateChart()
}, { deep: true })

// 组件挂载
onMounted(() => {
  initChart()
})

// 组件卸载时清理
import { onUnmounted } from 'vue'
onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
  window.removeEventListener('resize', () => {
    if (chartInstance) {
      chartInstance.resize()
    }
  })
})
</script>
