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
  
  const { epochs, train_loss, val_loss } = props.data
  
  return {
    title: {
      text: '训练/验证损失曲线',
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
          result += `${param.seriesName}: ${param.data.toFixed(4)}<br/>`
        })
        return result
      }
    },
    legend: {
      data: ['训练损失', '验证损失'],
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
      name: 'Loss',
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [
      {
        name: '训练损失',
        type: 'line',
        data: train_loss,
        smooth: true,
        lineStyle: {
          width: 2
        },
        itemStyle: {
          color: '#3B82F6'
        },
        emphasis: {
          itemStyle: {
            color: '#1D4ED8'
          }
        }
      },
      {
        name: '验证损失',
        type: 'line',
        data: val_loss,
        smooth: true,
        lineStyle: {
          width: 2
        },
        itemStyle: {
          color: '#EF4444'
        },
        emphasis: {
          itemStyle: {
            color: '#DC2626'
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
