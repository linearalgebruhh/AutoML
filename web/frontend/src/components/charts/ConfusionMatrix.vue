<template>
  <div ref="chartRef" class="w-full h-full" style="min-height: 300px;"></div>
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
const chartRef = ref(null)
let chartInstance = null

// 监听数据变化
watch(() => props.data, (newData) => {
  console.log('[ConfusionMatrix] 数据变化，准备更新图表:', newData)
  if (chartInstance) {
    // 使用 nextTick 确保数据完全更新后再更新图表
    nextTick(() => {
      updateChart()
    })
  } else {
    console.warn('[ConfusionMatrix] 图表实例不存在，尝试重新初始化')
    initChart()
  }
}, { deep: true, immediate: false })

// 生命周期
onMounted(() => {
  console.log('[ConfusionMatrix] 组件已挂载，准备初始化图表')
  // 延迟初始化，确保 DOM 完全渲染
  nextTick(() => {
    setTimeout(() => {
      initChart()
    }, 100)
  })
})

// 方法
const initChart = () => {
  if (chartRef.value) {
    try {
      chartInstance = echarts.init(chartRef.value)
      console.log('[ConfusionMatrix] 图表初始化成功，容器尺寸:', {
        width: chartRef.value.offsetWidth,
        height: chartRef.value.offsetHeight
      })
      
      // 使用 nextTick 确保 DOM 完全渲染后再更新图表
      nextTick(() => {
        setTimeout(() => {
          updateChart()
          // 强制调整大小
          chartInstance?.resize()
        }, 200)
      })
      
      // 响应式处理
      window.addEventListener('resize', () => {
        chartInstance?.resize()
      })
    } catch (error) {
      console.error('[ConfusionMatrix] 图表初始化失败:', error)
    }
  } else {
    console.warn('[ConfusionMatrix] chartRef.value 不存在')
  }
}

const updateChart = () => {
  console.log('[ConfusionMatrix] updateChart 被调用')
  
  if (!chartInstance) {
    console.warn('[ConfusionMatrix] ⚠️ 图表实例不存在，尝试重新初始化')
    // 尝试重新初始化
    if (chartRef.value) {
      try {
        chartInstance = echarts.init(chartRef.value)
        console.log('[ConfusionMatrix] ✅ 图表实例重新初始化成功')
      } catch (e) {
        console.error('[ConfusionMatrix] ❌ 重新初始化失败:', e)
        return
      }
    } else {
      console.warn('[ConfusionMatrix] ⚠️ chartRef.value 也不存在')
      return
    }
  }
  
  if (!props.data) {
    console.warn('[ConfusionMatrix] ⚠️ props.data 为空')
    return
  }
  
  console.log('[ConfusionMatrix] ✅ 接收到的数据:', props.data)
  console.log('[ConfusionMatrix] 数据类型:', typeof props.data)
  console.log('[ConfusionMatrix] 数据键:', Object.keys(props.data))
  
  const matrix = props.data.matrix || []
  const labels = props.data.labels || []
  
  console.log('[ConfusionMatrix] 矩阵:', matrix)
  console.log('[ConfusionMatrix] 标签:', labels)
  
  if (!Array.isArray(matrix) || matrix.length === 0) {
    console.warn('[ConfusionMatrix] ⚠️ 矩阵为空或不是数组，矩阵:', matrix, '类型:', typeof matrix)
    return
  }
  
  if (!Array.isArray(matrix[0])) {
    console.warn('[ConfusionMatrix] ⚠️ 矩阵第一行不是数组:', matrix[0])
    return
  }
  
  console.log('[ConfusionMatrix] ✅ 矩阵大小:', matrix.length, 'x', matrix[0]?.length)
  console.log('[ConfusionMatrix] ✅ 标签:', labels)
  
  // 准备热力图数据
  const heatmapData = []
  for (let i = 0; i < matrix.length; i++) {
    for (let j = 0; j < matrix[i].length; j++) {
      heatmapData.push([j, i, matrix[i][j]])
    }
  }
  
  // 计算最大值，处理空矩阵情况
  const maxValue = matrix.length > 0 && matrix[0]?.length > 0 
    ? Math.max(...matrix.flat().filter(v => typeof v === 'number'))
    : 1
  
  console.log('[ConfusionMatrix] 最大元素值:', maxValue)
  console.log('[ConfusionMatrix] 热力图数据点数量:', heatmapData.length)
  
  const option = {
    title: {
      text: '混淆矩阵',
      left: 'center',
      top: 10
    },
    tooltip: {
      position: 'top',
      formatter: (params) => {
        const [x, y, value] = params.data
        const trueLabel = labels[y] !== undefined ? labels[y] : `类别 ${y}`
        const predLabel = labels[x] !== undefined ? labels[x] : `类别 ${x}`
        return `真实: ${trueLabel}<br/>预测: ${predLabel}<br/>数量: ${value}`
      }
    },
    grid: {
      height: '60%',
      top: '20%',
      left: '10%',
      right: '10%'
    },
    xAxis: {
      type: 'category',
      data: labels.length > 0 ? labels : matrix[0]?.map((_, i) => `类别 ${i}`) || [],
      splitArea: {
        show: true
      },
      axisLabel: {
        interval: 0,
        rotate: labels.length > 5 ? 45 : 0
      },
      name: '预测标签',
      nameLocation: 'middle',
      nameGap: 40
    },
    yAxis: {
      type: 'category',
      data: labels.length > 0 ? labels : matrix.map((_, i) => `类别 ${i}`) || [],
      splitArea: {
        show: true
      },
      name: '真实标签',
      nameLocation: 'middle',
      nameGap: 50
    },
    visualMap: {
      min: 0,
      max: maxValue,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '-6%',
      itemHeight: 80,
      itemWidth: 30,
      textStyle: {
        fontSize: 11
      },
      inRange: {
        color: ['#ffffff', '#dbeafe', '#93c5fd', '#3b82f6', '#1d4ed8']
      }
    },
    series: [{
      name: '混淆矩阵',
      type: 'heatmap',
      data: heatmapData,
      label: {
        show: true,
        formatter: (params) => {
          return String(params.data[2])
        },
        color: '#000',
        fontSize: 12
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  }
  
  try {
    chartInstance.setOption(option, true) // true 表示不合并，完全替换
    // 强制调整大小以确保图表正确显示
    setTimeout(() => {
      chartInstance?.resize()
    }, 50)
    console.log('[ConfusionMatrix] 图表更新成功')
  } catch (error) {
    console.error('[ConfusionMatrix] 图表更新失败:', error)
  }
}
</script>
