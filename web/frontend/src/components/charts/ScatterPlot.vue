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
  if (!props.data || !props.data.data) return {}
  
  const { x_column, y_column, data, correlation } = props.data
  
  return {
    title: {
      text: `${x_column} vs ${y_column}`,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: function(params) {
        return `
          <div>
            <strong>${x_column}:</strong> ${params.data[0].toFixed(2)}<br/>
            <strong>${y_column}:</strong> ${params.data[1].toFixed(2)}
          </div>
        `
      }
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '10%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: x_column,
      nameLocation: 'middle',
      nameGap: 30,
      axisLabel: {
        formatter: '{value}'
      }
    },
    yAxis: {
      type: 'value',
      name: y_column,
      nameLocation: 'middle',
      nameGap: 50,
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [
      {
        name: '散点图',
        type: 'scatter',
        data: data.map(point => [point.x, point.y]),
        symbolSize: 6,
        itemStyle: {
          color: '#3B82F6',
          opacity: 0.6
        },
        emphasis: {
          itemStyle: {
            color: '#1D4ED8',
            opacity: 1
          }
        }
      }
    ],
    legend: {
      data: [`相关系数: ${correlation.toFixed(3)}`],
      top: '5%'
    }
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
