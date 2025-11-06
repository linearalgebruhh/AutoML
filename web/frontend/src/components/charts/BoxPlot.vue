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
  if (!props.data) return {}
  
  const { q1, q2, q3, lower_whisker, upper_whisker, outliers, mean, std } = props.data
  
  // 构建箱线图数据
  const boxData = [
    [lower_whisker, q1, q2, q3, upper_whisker]
  ]
  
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
      trigger: 'item',
      formatter: function(params) {
        if (params.seriesName === '箱线图') {
          return `
            <div>
              <strong>${props.data.column}</strong><br/>
              最小值: ${lower_whisker.toFixed(2)}<br/>
              Q1: ${q1.toFixed(2)}<br/>
              中位数: ${q2.toFixed(2)}<br/>
              Q3: ${q3.toFixed(2)}<br/>
              最大值: ${upper_whisker.toFixed(2)}<br/>
              均值: ${mean.toFixed(2)}<br/>
              标准差: ${std.toFixed(2)}
            </div>
          `
        } else if (params.seriesName === '异常值') {
          return `异常值: ${params.data[1].toFixed(2)}`
        }
        return ''
      }
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: [props.data.column],
      axisLabel: {
        fontSize: 12
      }
    },
    yAxis: {
      type: 'value',
      name: '数值',
      axisLabel: {
        formatter: '{value}'
      }
    },
    series: [
      {
        name: '箱线图',
        type: 'boxplot',
        data: boxData,
        itemStyle: {
          color: '#3B82F6',
          borderColor: '#1D4ED8'
        },
        emphasis: {
          itemStyle: {
            color: '#1D4ED8',
            borderColor: '#1E40AF'
          }
        }
      },
      {
        name: '异常值',
        type: 'scatter',
        data: outliers.map(outlier => [0, outlier]),
        itemStyle: {
          color: '#EF4444',
          opacity: 0.7
        },
        symbolSize: 6
      }
    ],
    legend: {
      data: ['箱线图', '异常值'],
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
