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
  
  const categories = props.data.data.map(item => item.category)
  const counts = props.data.data.map(item => item.count)
  const percentages = props.data.data.map(item => item.percentage)
  
  return {
    title: {
      text: `${props.data.column} 分布`,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: function(params) {
        const data = params[0]
        const index = data.dataIndex
        return `
          <div>
            <strong>${data.name}</strong><br/>
            频数: ${counts[index]}<br/>
            比例: ${percentages[index].toFixed(1)}%
          </div>
        `
      }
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
      data: categories,
      axisLabel: {
        rotate: 45,
        fontSize: 12
      }
    },
    yAxis: [
      {
        type: 'value',
        name: '频数',
        position: 'left',
        axisLabel: {
          formatter: '{value}'
        }
      },
      {
        type: 'value',
        name: '比例 (%)',
        position: 'right',
        axisLabel: {
          formatter: '{value}%'
        }
      }
    ],
    series: [
      {
        name: '频数',
        type: 'bar',
        data: counts,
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
        name: '比例',
        type: 'line',
        yAxisIndex: 1,
        data: percentages,
        itemStyle: {
          color: '#EF4444'
        },
        lineStyle: {
          width: 2
        },
        symbol: 'circle',
        symbolSize: 6
      }
    ],
    legend: {
      data: ['频数', '比例'],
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
